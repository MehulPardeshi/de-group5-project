-- Serving tables (#23): the tables the four research questions read from.
-- A small star schema built from the integrated layer:
--   serving.dim_airport               one row per origin airport in the BTS data
--   serving.dim_date                  one row per day, Jan 1, 2025 - Aug 31, 2026
--   serving.fact_airport_day          airport x day: flights, rates, delay-cause minutes,
--                                     bad weather (study airports) and severe weather (busiest airports)
--   serving.fact_airport_airline_day  airport x airline x day, with bad weather (Q3)
--   serving.airport_month_usual       "usual" rates per airport and month (#76), for Q4
--
-- Inputs (run these first; order in pipeline/README.md):
--   integrated.bts_daily_airport, integrated.bts_daily_airport_airline  (pipeline/bts/integrate.sql)
--   integrated.noaa_daily                                               (pipeline/noaa_weather/integrate.py)
--   integrated.airport_daily_severe_weather                             (pipeline/storm_events, #100)
--   integrated.airport_bridge                                           (pipeline/ourairports/bridge.sql)
--   clean.airports                                                      (pipeline/ourairports/clean.sql)
--
-- Run:
--   docker compose exec -T postgres psql -U de -d de_group5 -v ON_ERROR_STOP=1 < pipeline/serving/serving.sql

CREATE SCHEMA IF NOT EXISTS serving;

BEGIN;

DROP TABLE IF EXISTS serving.airport_month_usual;
DROP TABLE IF EXISTS serving.fact_airport_airline_day;
DROP TABLE IF EXISTS serving.fact_airport_day;
DROP TABLE IF EXISTS serving.dim_date;
DROP TABLE IF EXISTS serving.dim_airport;

-- Airports: every origin airport that appears in the BTS data, with names and
-- coordinates from OurAirports and the weather keys for the six study airports.
CREATE TABLE serving.dim_airport AS
SELECT
    o.airport,
    a.name AS airport_name,
    a.city,
    a.state,
    a.latitude,
    a.longitude,
    b.ghcnd_station,
    b.county_name,
    b.nws_zone_code,
    b.airport_iata IS NOT NULL AS study_airport,
    COALESCE(b.busiest_airport, false) AS busiest_airport
FROM (SELECT DISTINCT airport FROM integrated.bts_daily_airport) AS o
LEFT JOIN clean.airports AS a ON a.iata_code = o.airport
LEFT JOIN integrated.airport_bridge AS b ON b.airport_iata = o.airport;

ALTER TABLE serving.dim_airport ADD PRIMARY KEY (airport);

-- Dates in the study period.
CREATE TABLE serving.dim_date AS
SELECT
    d::DATE AS flight_date,
    EXTRACT(YEAR FROM d)::INTEGER AS year,
    EXTRACT(MONTH FROM d)::INTEGER AS month,
    TO_CHAR(d, 'YYYY-MM') AS year_month,
    EXTRACT(ISODOW FROM d)::INTEGER AS day_of_week,
    EXTRACT(ISODOW FROM d) IN (6, 7) AS is_weekend
FROM generate_series(DATE '2025-01-01', DATE '2026-08-31', INTERVAL '1 day') AS d;

ALTER TABLE serving.dim_date ADD PRIMARY KEY (flight_date);

-- Airport-day fact (Q1, Q2, Q4). Weather columns are NULL where we have no data:
-- bad_weather only for the six study airports, severe only for the four busiest
-- airports and only for days the Storm Events table covers.
CREATE TABLE serving.fact_airport_day AS
SELECT
    f.airport,
    f.flight_date,
    f.scheduled_flights,
    f.cancelled_flights,
    f.non_cancelled_flights,
    f.late_departures,
    f.delay_rate,
    f.cancellation_rate,
    f.carrier_delay_min,
    f.weather_delay_min,
    f.nas_delay_min,
    f.security_delay_min,
    f.late_aircraft_delay_min,
    f.carrier_delay_min + f.weather_delay_min + f.nas_delay_min
        + f.security_delay_min + f.late_aircraft_delay_min AS total_cause_delay_min,
    w.bad_weather,
    w.rain_threshold_met,
    w.snow_threshold_met,
    w.wind_threshold_met,
    w.selected_weather_flag_present,
    s.severe,
    s.event_count AS storm_event_count,
    s.event_types AS storm_event_types
FROM integrated.bts_daily_airport AS f
LEFT JOIN integrated.noaa_daily AS w
    ON w.airport = f.airport AND w.weather_date = f.flight_date
LEFT JOIN integrated.airport_daily_severe_weather AS s
    ON s.airport_iata = f.airport AND s.event_date = f.flight_date;

ALTER TABLE serving.fact_airport_day ADD PRIMARY KEY (airport, flight_date);
ALTER TABLE serving.fact_airport_day
    ADD FOREIGN KEY (airport) REFERENCES serving.dim_airport (airport),
    ADD FOREIGN KEY (flight_date) REFERENCES serving.dim_date (flight_date);

-- Airport-airline-day fact (Q3), with the same bad-weather flag.
CREATE TABLE serving.fact_airport_airline_day AS
SELECT
    f.airport,
    f.airline,
    f.flight_date,
    f.scheduled_flights,
    f.cancelled_flights,
    f.non_cancelled_flights,
    f.late_departures,
    f.delay_rate,
    f.cancellation_rate,
    f.weather_delay_min,
    w.bad_weather
FROM integrated.bts_daily_airport_airline AS f
LEFT JOIN integrated.noaa_daily AS w
    ON w.airport = f.airport AND w.weather_date = f.flight_date;

ALTER TABLE serving.fact_airport_airline_day ADD PRIMARY KEY (airport, airline, flight_date);
ALTER TABLE serving.fact_airport_airline_day
    ADD FOREIGN KEY (airport) REFERENCES serving.dim_airport (airport),
    ADD FOREIGN KEY (flight_date) REFERENCES serving.dim_date (flight_date);

-- "Usual" rates (#76): the median daily rate on non-bad-weather days at the same
-- airport in the same year and month. Study airports only. Days with no delay
-- rate (every flight cancelled) are skipped, not counted as 0.
CREATE TABLE serving.airport_month_usual AS
SELECT
    f.airport,
    d.year_month,
    COUNT(*) AS good_weather_days,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.delay_rate)
        FILTER (WHERE f.delay_rate IS NOT NULL) AS usual_delay_rate,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.cancellation_rate) AS usual_cancellation_rate
FROM serving.fact_airport_day AS f
JOIN serving.dim_date AS d ON d.flight_date = f.flight_date
WHERE f.bad_weather = 'no'
GROUP BY f.airport, d.year_month;

ALTER TABLE serving.airport_month_usual ADD PRIMARY KEY (airport, year_month);

-- Checks: stop with an error if the serving tables don't match their inputs.
DO $$
DECLARE
    flights_day BIGINT;
    flights_airline BIGINT;
    study_days INTEGER;
    study_unflagged INTEGER;
    busiest_days INTEGER;
    usual_rows INTEGER;
BEGIN
    SELECT SUM(scheduled_flights) INTO flights_day FROM serving.fact_airport_day;
    SELECT SUM(scheduled_flights) INTO flights_airline FROM serving.fact_airport_airline_day;
    IF flights_day <> 11730351 OR flights_airline <> 11730351 THEN
        RAISE EXCEPTION 'Flight totals differ from clean.bts_flights: % and %', flights_day, flights_airline;
    END IF;

    SELECT COUNT(*), COUNT(*) FILTER (WHERE f.bad_weather IS NULL)
    INTO study_days, study_unflagged
    FROM serving.fact_airport_day AS f
    JOIN serving.dim_airport AS a USING (airport)
    WHERE a.study_airport;
    IF study_days <> 6 * 608 OR study_unflagged > 0 THEN
        RAISE EXCEPTION 'Study airports: % airport-days (expected 3,648), % without a weather flag', study_days, study_unflagged;
    END IF;

    SELECT COUNT(*) INTO busiest_days
    FROM serving.fact_airport_day AS f
    JOIN serving.dim_airport AS a USING (airport)
    WHERE a.busiest_airport AND f.severe IS NOT NULL;
    IF busiest_days = 0 THEN
        RAISE EXCEPTION 'No severe-weather flags joined for the busiest airports';
    END IF;

    SELECT COUNT(*) INTO usual_rows FROM serving.airport_month_usual;
    IF usual_rows <> 6 * 20 THEN
        RAISE EXCEPTION 'airport_month_usual has % rows (expected 120: 6 airports x 20 months)', usual_rows;
    END IF;
END $$;

COMMIT;

-- Summary for the PR and the slides.
SELECT 'dim_airport' AS table_name, COUNT(*) AS row_count FROM serving.dim_airport
UNION ALL SELECT 'dim_date', COUNT(*) FROM serving.dim_date
UNION ALL SELECT 'fact_airport_day', COUNT(*) FROM serving.fact_airport_day
UNION ALL SELECT 'fact_airport_airline_day', COUNT(*) FROM serving.fact_airport_airline_day
UNION ALL SELECT 'airport_month_usual', COUNT(*) FROM serving.airport_month_usual;

SELECT f.airport,
       COUNT(*) AS days,
       COUNT(*) FILTER (WHERE f.bad_weather = 'yes') AS bad_weather_days,
       COUNT(*) FILTER (WHERE f.severe) AS severe_days,
       MAX(f.flight_date) FILTER (WHERE f.severe IS NOT NULL) AS storm_data_through
FROM serving.fact_airport_day AS f
JOIN serving.dim_airport AS a USING (airport)
WHERE a.study_airport
GROUP BY f.airport
ORDER BY f.airport;
