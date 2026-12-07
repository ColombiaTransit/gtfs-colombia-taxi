# gtfs-colombia-taxi

Taxi service areas in Colombia with their official tariffs, as a GTFS-Flex
feed for [OpenTripPlanner's TaxiRouting module](https://github.com/HSLdevcom/OpenTripPlanner/blob/v2/doc/user/sandbox/Taxi.md)
(HSL). With it, OTP can plan a taxi leg to or from transit (for example from
an airport to the bus terminal) or a taxi for the whole trip, and
Digitransit shows the taxi leg with the operator and the tariff text.

Latest feed: `https://github.com/ColombiaTransit/gtfs-colombia-taxi/releases/download/latest/gtfs-colombia-taxi.zip`

## Areas

| id | Area | Tariffs |
|---|---|---|
| `bogota` | Bogotá: urban area (*Bogotá ciudad*), including El Dorado (BOG) and the bus terminals | Decreto Distrital 042 de 2026 |
| `monteria` | Montería: urban perimeter, Los Garzones airport (MTR), Estadio Jaraguay | Decreto 00010 de 2026 |

## How the feed is built

`data/services.yaml` lists the service areas; `data/<id>.geojson` holds each
area. `python scripts/build.py` writes `dist/gtfs-colombia-taxi.zip`:

- one agency, one route (`route_type` 1500, Taxi Service) and one trip per area;
- the trip has two `stop_times` over the same `locations.geojson` area, with a
  full-day window (`00:00:00`–`24:00:00`), `pickup_type` 2 on the first and
  `drop_off_type` 2 on the second (what TaxiRouting requires);
- `booking_rules.txt` carries the tariff text (`message`), shown by
  Digitransit on the taxi leg;
- `calendar.txt` runs every day from `start_date` to `end_date`.

The workflow *Build, validate and release GTFS* builds the feed on every
change, validates it with the MobilityData GTFS validator and updates the
release `latest`. It also runs monthly and fails when `end_date` is less than
30 days away.

## Bogotá

- Area: OpenStreetMap relation 7426387 (*Bogotá ciudad*) plus 100 m,
  simplified to 20 m. Soacha and the other neighbouring municipalities have
  their own tariffs and are not included.
- Tariffs (Decreto Distrital 042 de 2026, in force 12 February 2026, basic
  taxi without the *excelencia operacional* factor): unit $159 per 100 m or
  24 s waiting; start $4.500; minimum $8.000; surcharges airport / Puente
  Aéreo $8.000, night (19:00–06:00), Sunday or holiday $3.800, door to door
  $1.400. Ordered by app: $1.625 per km, start $4.600, minimum $8.100.

## Montería

- Area: OpenStreetMap relation 14702718 (*Perímetro Urbano Montería*) plus
  150 m, the aerodrome MTR plus 500 m and Estadio Jaraguay plus 400 m,
  simplified to 15 m. The Coliseo de Ferias (Miguel Villamil Muñoz) is not in
  OpenStreetMap and is not included yet.
- Tariffs (Decreto 00010 de 2026, 9 January 2026): urban $11.000 up to 4 km,
  then $1.000 per km, at most $15.000; airport – urban area or bus terminal
  $33.000 (up to 15 km, then $1.000 per km, at most $40.000); airport –
  Estadio Jaraguay $39.000; airport – Coliseo de Ferias $42.000; urban area –
  Estadio Jaraguay $17.000, – Coliseo de Ferias $19.000; per hour $35.000;
  night surcharge (21:00–05:00) $1.000; no Sunday or holiday surcharge.
- The decree has no end date: `end_date` is set to 2027-06-30. Update the
  tariffs and dates when a new decree is issued.

## Adding an area

1. Draw or export the area as `data/<id>.geojson` (one Polygon or
   MultiPolygon feature). Include the transit stops a taxi should connect to
   (airport, bus terminal), since OTP only offers a taxi when both ends lie in
   the same area.
2. Add an entry to `data/services.yaml` with the tariff source.
3. In otp-docker nothing changes: all areas are in the same feed.

Area geometry © OpenStreetMap contributors, ODbL.
