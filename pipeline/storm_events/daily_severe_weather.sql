-- Issue #100: Daily severe-weather flags for ORD, DEN, ATL and DFW
-- Dataset: clean.storm_events
-- Analysis window: 2025-01-01 through 2026-08-31 (inclusive).
--
-- The airport keys come from integrated.airport_bridge, created by
-- pipeline/ourairports/bridge.sql. The bridge columns used here are
-- airport_iata, state_fips, county_fips and forecast_zone_fips.
--
-- CZ_TYPE = 'C': match state_fips + county_fips
-- CZ_TYPE = 'Z': match state_fips + forecast_zone_fips
-- CZ_TYPE = 'M': excluded (marine records do not map to airport counties/zones)
-- Multi-day events are counted on every active calendar day, inclusive.
-- clean.storm_events has begin_date and end_local; it does not have end_date.

CREATE SCHEMA IF NOT EXISTS integrated;

DROP TABLE IF EXISTS integrated.airport_daily_severe_weather;

CREATE TABLE integrated.airport_daily_severe_weather AS
WITH
params AS (
    SELECT DATE '2025-01-01' AS analysis_start,
           DATE '2026-08-31' AS analysis_end
),
study_airports AS (
    SELECT airport_iata
    FROM (VALUES ('ORD'), ('DEN'), ('ATL'), ('DFW')) AS a(airport_iata)
),
airport_bridge AS (
    SELECT
        b.airport_iata::TEXT AS airport_iata,
        b.state_fips::INTEGER AS state_fips,
        b.county_fips::INTEGER AS county_fips,
        b.forecast_zone_fips::INTEGER AS forecast_zone_fips
    FROM integrated.airport_bridge AS b
    INNER JOIN study_airports AS s
        ON s.airport_iata = b.airport_iata
),
calendar AS (
    SELECT s.airport_iata, d.calendar_date::DATE AS calendar_date
    FROM study_airports AS s
    CROSS JOIN params AS p
    CROSS JOIN LATERAL generate_series(
        p.analysis_start, p.analysis_end, INTERVAL '1 day'
    ) AS d(calendar_date)
),
event_days AS (
    SELECT
        se.event_id,
        se.event_type,
        se.state_fips,
        se.cz_type,
        se.cz_fips,
        active_day::DATE AS event_date
    FROM clean.storm_events AS se
    CROSS JOIN params AS p
    CROSS JOIN LATERAL generate_series(
        GREATEST(se.begin_date, p.analysis_start),
        LEAST(COALESCE(se.end_local::DATE, se.begin_date), p.analysis_end),
        INTERVAL '1 day'
    ) AS active_day
    WHERE se.begin_date <= p.analysis_end
      AND COALESCE(se.end_local::DATE, se.begin_date) >= p.analysis_start
      AND se.cz_type IN ('C', 'Z')
),
matched_events AS (
    SELECT
        b.airport_iata,
        ed.event_date,
        ed.event_id,
        ed.event_type
    FROM event_days AS ed
    INNER JOIN airport_bridge AS b
        ON ed.state_fips = b.state_fips
       AND (
            (ed.cz_type = 'C' AND ed.cz_fips = b.county_fips)
         OR (ed.cz_type = 'Z' AND ed.cz_fips = b.forecast_zone_fips)
       )
),
daily_event_summary AS (
    SELECT
        airport_iata,
        event_date,
        COUNT(DISTINCT event_id)::INTEGER AS event_count,
        ARRAY_AGG(DISTINCT event_type ORDER BY event_type)
            FILTER (WHERE event_type IS NOT NULL) AS event_types
    FROM matched_events
    GROUP BY airport_iata, event_date
)
SELECT
    c.airport_iata,
    c.calendar_date AS event_date,
    (COALESCE(d.event_count, 0) > 0) AS severe,
    COALESCE(d.event_count, 0)::INTEGER AS event_count,
    COALESCE(d.event_types, ARRAY[]::TEXT[]) AS event_types
FROM calendar AS c
LEFT JOIN daily_event_summary AS d
    ON d.airport_iata = c.airport_iata
   AND d.event_date = c.calendar_date
ORDER BY c.airport_iata, c.calendar_date;

ALTER TABLE integrated.airport_daily_severe_weather
    ADD PRIMARY KEY (airport_iata, event_date);

CREATE INDEX airport_daily_severe_weather_date_idx
    ON integrated.airport_daily_severe_weather (event_date);

-- Validation 1: expected output is 4 airports x 608 days = 2,432 rows.
SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT airport_iata) AS airport_count,
    MIN(event_date) AS first_date,
    MAX(event_date) AS last_date
FROM integrated.airport_daily_severe_weather;

-- Validation 2: severe days and event records by airport.
SELECT
    airport_iata,
    COUNT(*) AS calendar_days,
    COUNT(*) FILTER (WHERE severe) AS severe_days,
    SUM(event_count) AS airport_event_days
FROM integrated.airport_daily_severe_weather
GROUP BY airport_iata
ORDER BY airport_iata;

-- Validation 3: this should return no rows.
SELECT airport_iata, event_date, COUNT(*) AS duplicate_rows
FROM integrated.airport_daily_severe_weather
GROUP BY airport_iata, event_date
HAVING COUNT(*) > 1;

-- Validation 4: confirm the four study airports are present in the bridge.
SELECT airport_iata, state_fips, county_fips, forecast_zone_fips
FROM integrated.airport_bridge
WHERE airport_iata IN ('ORD', 'DEN', 'ATL', 'DFW')
ORDER BY airport_iata;
