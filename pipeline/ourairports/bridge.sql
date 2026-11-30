-- Airport bridge (#98): one row per study airport, linking the keys each dataset uses.
--   BTS flights        -> airport_iata
--   NOAA daily weather -> ghcnd_station
--   NOAA Storm Events  -> state_fips + county_fips (CZ_TYPE 'C') or forecast_zone_fips (CZ_TYPE 'Z')
--
-- Sources (looked up Nov 30, 2026; details in notes.md):
--   coordinates and names: clean.airports (OurAirports)
--   GHCND stations: pipeline/noaa_weather/notes.md (NOAA CDO station records)
--   county and forecast zone: https://api.weather.gov/points/<lat>,<lon> at each airport's coordinates
--   state FIPS: US Census ANSI/FIPS state codes
--
-- Run after clean.sql:
--   docker compose exec -T postgres psql -U de -d de_group5 < pipeline/ourairports/bridge.sql

CREATE SCHEMA IF NOT EXISTS integrated;
CREATE SCHEMA IF NOT EXISTS serving;

BEGIN;

DROP TABLE IF EXISTS integrated.airport_bridge;

CREATE TABLE integrated.airport_bridge AS
WITH lookups (airport_iata, ghcnd_station, state_fips, county_fips, county_name, forecast_zone_fips, nws_zone_code) AS (
    VALUES
        ('ATL', 'USW00013874', 13,  63, 'Clayton',   55, 'GAZ055'),
        ('DEN', 'USW00003017',  8,  31, 'Denver',    40, 'COZ040'),
        ('DFW', 'USW00003927', 48, 439, 'Tarrant',  118, 'TXZ118'),
        ('JFK', 'USW00094789', 36,  81, 'Queens',   178, 'NYZ178'),
        ('ORD', 'USW00094846', 17,  31, 'Cook',     104, 'ILZ104'),
        ('PIT', 'USW00094823', 42,   3, 'Allegheny', 21, 'PAZ021')
)
SELECT
    l.airport_iata,
    a.name AS airport_name,
    a.state,
    a.latitude,
    a.longitude,
    l.ghcnd_station,
    l.state_fips,
    l.county_fips,
    l.county_name,
    l.forecast_zone_fips,
    l.nws_zone_code,
    l.airport_iata IN ('ORD', 'DEN', 'ATL', 'DFW') AS busiest_airport
FROM lookups AS l
JOIN clean.airports AS a
    ON a.iata_code = l.airport_iata;

ALTER TABLE integrated.airport_bridge ADD PRIMARY KEY (airport_iata);

-- Stop with an error if any study airport is missing from clean.airports or has a blank key.
DO $$
DECLARE
    n_rows INTEGER;
    n_blank INTEGER;
BEGIN
    SELECT COUNT(*) INTO n_rows FROM integrated.airport_bridge;
    SELECT COUNT(*) INTO n_blank
    FROM integrated.airport_bridge
    WHERE ghcnd_station IS NULL OR state_fips IS NULL
       OR county_fips IS NULL OR forecast_zone_fips IS NULL;
    IF n_rows <> 6 OR n_blank > 0 THEN
        RAISE EXCEPTION 'Airport bridge check failed: % rows (expected 6), % with blank keys', n_rows, n_blank;
    END IF;
END $$;

COMMIT;

SELECT airport_iata, airport_name, ghcnd_station, state_fips, county_fips, county_name,
       forecast_zone_fips, nws_zone_code, busiest_airport
FROM integrated.airport_bridge
ORDER BY airport_iata;
