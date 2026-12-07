"""Build a GTFS-Flex feed of taxi service areas from data/services.yaml.

Each service becomes one agency, one route (route_type 15xx) and one
demand-responsive trip with two stop_times over the same area in
locations.geojson: the shape OpenTripPlanner's TaxiRouting sandbox expects
(unscheduled, full-day window, pickup_type/drop_off_type 2).

    python scripts/build.py [--out dist/gtfs-colombia-taxi.zip]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"


def table(rows: list[dict], fields: list[str]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in fields})
    return buf.getvalue()


def ymd(value) -> str:
    if isinstance(value, (dt.date, dt.datetime)):
        return value.strftime("%Y%m%d")
    return str(value).replace("-", "")


def build(config: dict) -> dict[str, str]:
    feed = config["feed"]
    services = config["services"]
    agencies, routes, trips, stop_times, calendar, rules, features = [], [], [], [], [], [], []
    starts, ends = [], []
    for s in services:
        sid = s["id"]
        zone = json.loads((DATA / s["zone"]).read_text(encoding="utf-8"))
        feats = zone["features"] if zone.get("type") == "FeatureCollection" else [zone]
        if len(feats) != 1:
            raise SystemExit(f"{s['zone']}: expected exactly one feature")
        feat = feats[0]
        if feat["geometry"]["type"] not in ("Polygon", "MultiPolygon"):
            raise SystemExit(f"{s['zone']}: geometry must be a Polygon or MultiPolygon")
        features.append({
            "type": "Feature",
            "id": sid,
            "properties": {"stop_name": f"Taxi {s['city']}", "stop_desc": feat["properties"].get("name", "")},
            "geometry": feat["geometry"],
        })
        agencies.append({"agency_id": sid, "agency_name": s["agency_name"], "agency_url": s["agency_url"],
                         "agency_timezone": feed["timezone"], "agency_lang": feed["lang"]})
        routes.append({"route_id": sid, "agency_id": sid, "route_short_name": s["route_short_name"],
                       "route_long_name": s["route_long_name"], "route_type": s["route_type"],
                       "route_desc": s["source"]})
        calendar.append({"service_id": sid, **{d: 1 for d in ("monday", "tuesday", "wednesday", "thursday",
                         "friday", "saturday", "sunday")},
                         "start_date": ymd(s["start_date"]), "end_date": ymd(s["end_date"])})
        starts.append(ymd(s["start_date"]))
        ends.append(ymd(s["end_date"]))
        trips.append({"route_id": sid, "service_id": sid, "trip_id": sid})
        rules.append({"booking_rule_id": sid, "booking_type": 0, "message": " ".join(s["message"].split()),
                      "info_url": s.get("info_url", s["agency_url"])})
        common = {"trip_id": sid, "location_id": sid, "start_pickup_drop_off_window": "00:00:00",
                  "end_pickup_drop_off_window": "24:00:00", "pickup_booking_rule_id": sid,
                  "drop_off_booking_rule_id": sid}
        stop_times.append({**common, "stop_sequence": 0, "pickup_type": 2, "drop_off_type": 1})
        stop_times.append({**common, "stop_sequence": 1, "pickup_type": 1, "drop_off_type": 2})

    version = dt.date.today().strftime("%Y.%m.%d")
    return {
        "agency.txt": table(agencies, ["agency_id", "agency_name", "agency_url", "agency_timezone", "agency_lang"]),
        "routes.txt": table(routes, ["route_id", "agency_id", "route_short_name", "route_long_name", "route_desc",
                                     "route_type"]),
        "trips.txt": table(trips, ["route_id", "service_id", "trip_id"]),
        "stop_times.txt": table(stop_times, ["trip_id", "location_id", "stop_sequence",
                                             "start_pickup_drop_off_window", "end_pickup_drop_off_window",
                                             "pickup_type", "drop_off_type", "pickup_booking_rule_id",
                                             "drop_off_booking_rule_id"]),
        "calendar.txt": table(calendar, ["service_id", "monday", "tuesday", "wednesday", "thursday", "friday",
                                         "saturday", "sunday", "start_date", "end_date"]),
        "booking_rules.txt": table(rules, ["booking_rule_id", "booking_type", "message", "info_url"]),
        "locations.geojson": json.dumps({"type": "FeatureCollection", "features": features},
                                        ensure_ascii=False, separators=(",", ":")),
        "feed_info.txt": table([{"feed_publisher_name": feed["publisher_name"],
                                 "feed_publisher_url": feed["publisher_url"], "feed_lang": feed["lang"],
                                 "feed_contact_url": feed.get("contact_url", feed["publisher_url"]),
                                 "feed_start_date": min(starts), "feed_end_date": max(ends),
                                 "feed_version": version}],
                               ["feed_publisher_name", "feed_publisher_url", "feed_lang", "feed_contact_url",
                                "feed_start_date", "feed_end_date", "feed_version"]),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "dist" / "gtfs-colombia-taxi.zip"))
    args = ap.parse_args()
    config = yaml.safe_load((DATA / "services.yaml").read_text(encoding="utf-8"))
    files = build(config)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            z.writestr(name, text)
    print(f"{out}: {len(config['services'])} service area(s)")


if __name__ == "__main__":
    main()
