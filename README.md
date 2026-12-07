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
| `medellin` | Medellín: urban perimeter and José María Córdova airport (MDE, Rionegro) | Resolución 202650004167 de 2026 |
| `cali` | Cali: urban area (*Cali ciudad*); not the airport (Palmira) | Decreto 4112.010.20.1084 de 2025 |
| `bucaramanga` | Bucaramanga metropolitan area: Bucaramanga, Floridablanca, Girón, Piedecuesta and Palonegro airport (BGA) | Acuerdo Metropolitano 003 de 2026 |
| `santa_marta` | Santa Marta: urban perimeter (with El Rodadero) and Simón Bolívar airport (SMR) | Decreto Distrital 235 de 2026 |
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

## Medellín

- Area: OpenStreetMap relation 3541280 (*Perímetro Urbano Medellín*) plus
  100 m, and the aerodrome MDE plus 500 m. Bello, Envigado, Itagüí and the
  other municipalities of the Valle de Aburrá are not included.
- Tariffs (from 2 February 2026, Alcaldía de Medellín): start $5.900, $200
  per 82 m, waiting $300 per minute, minimum $8.300, per hour $35.800; fixed
  fare Medellín – José María Córdova airport $132.000.

## Cali

- Area: OpenStreetMap relation 8811628 (*Cali ciudad*) plus 100 m. The
  airport Alfonso Bonilla Aragón lies in Palmira, with other tariffs, and is
  not included.
- Tariffs (Decreto 4112.010.20.1084 de 2025, 27 December 2025, basic level):
  start $3.700, $150 per 80 m, minimum $7.100; night (19:00–06:00), Sunday
  or holiday surcharge $1.800.

## Bucaramanga

- Area: OpenStreetMap relations 13473403 (*Perímetro Urbano Bucaramanga*)
  and 19977955 (*Perímetro Urbano de Floridablanca*) plus 100 m; Girón and
  Piedecuesta have no urban perimeter in OpenStreetMap, so 2,5 km around
  their centres within each municipality; the aerodrome BGA (Lebrija) plus
  500 m.
- Tariffs (Acuerdo Metropolitano 003 de 2026, from 5 January 2026, the same
  in the four municipalities): taximeter; minimum $9.100, minimum with night
  surcharge $10.200, minimum to Palonegro airport $21.000. The unit value is
  not in the sources found yet.

## Santa Marta

- Area: OpenStreetMap relation 13994662 (*Perímetro Urbano Santa Marta*) plus
  100 m and the aerodrome SMR plus 500 m. Taganga lies outside the perimeter.
- Tariffs (Decreto Distrital 235 de 2026, 23 January 2026): unit $121 per
  100 m or 40 s waiting, minimum $8.600, night / Sunday / holiday surcharges
  (amounts differ between sources, so not in the text yet); fixed fare
  Santa Marta – Simón Bolívar airport $40.136.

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
