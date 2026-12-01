-- Q3 (#104): Under similar weather at the same airport, which airlines have the
-- lowest delay and cancellation rates?
-- Reads only from the serving tables (#23). Six study airports, Jan 2025 - Aug 2026.
--
-- "Same weather" means the same airport on days with the same bad_weather flag
-- (#76: NOAA rain, snow, wind or weather-type thresholds). Every airline at an
-- airport shares that airport's flag for the day, so airlines are compared on
-- the same days. Days flagged 'unknown' (no weather reading) are left out.
--
-- Rates are worked out from the summed counts, not by averaging the daily rates,
-- so a day with 300 flights counts more than a day with 3:
--   delay rate        = late departures / non-cancelled flights
--   cancellation rate = cancelled flights / scheduled flights
--
-- Minimum sample: an airline is ranked at an airport only if it has at least
-- 1,000 scheduled flights there on bad-weather days AND on good-weather days.
-- At a 20% delay rate that keeps the margin of error near +/- 2.5 points.
-- 52 of the 66 airport-airline pairs pass.

-- Rates per airport, airline and weather type, with the airline's name.
CREATE OR REPLACE TEMP VIEW q3_rates AS
SELECT
    f.airport,
    f.airline,
    CASE f.airline
        WHEN 'AA' THEN 'American'   WHEN 'AS' THEN 'Alaska'    WHEN 'B6' THEN 'JetBlue'
        WHEN 'DL' THEN 'Delta'      WHEN 'F9' THEN 'Frontier'  WHEN 'G4' THEN 'Allegiant'
        WHEN 'HA' THEN 'Hawaiian'   WHEN 'MQ' THEN 'Envoy'     WHEN 'NK' THEN 'Spirit'
        WHEN 'OH' THEN 'PSA'        WHEN 'OO' THEN 'SkyWest'   WHEN 'UA' THEN 'United'
        WHEN 'WN' THEN 'Southwest'  WHEN 'YX' THEN 'Republic'  ELSE f.airline
    END AS airline_name,
    SUM(f.scheduled_flights) FILTER (WHERE f.bad_weather = 'no') AS good_flights,
    SUM(f.scheduled_flights) FILTER (WHERE f.bad_weather = 'yes') AS bad_flights,
    SUM(f.late_departures) FILTER (WHERE f.bad_weather = 'no')::NUMERIC
        / SUM(f.non_cancelled_flights) FILTER (WHERE f.bad_weather = 'no') AS good_delay_rate,
    SUM(f.late_departures) FILTER (WHERE f.bad_weather = 'yes')::NUMERIC
        / SUM(f.non_cancelled_flights) FILTER (WHERE f.bad_weather = 'yes') AS bad_delay_rate,
    SUM(f.cancelled_flights) FILTER (WHERE f.bad_weather = 'no')::NUMERIC
        / SUM(f.scheduled_flights) FILTER (WHERE f.bad_weather = 'no') AS good_cancel_rate,
    SUM(f.cancelled_flights) FILTER (WHERE f.bad_weather = 'yes')::NUMERIC
        / SUM(f.scheduled_flights) FILTER (WHERE f.bad_weather = 'yes') AS bad_cancel_rate
FROM serving.fact_airport_airline_day AS f
WHERE f.bad_weather IN ('yes', 'no')
GROUP BY f.airport, f.airline
HAVING SUM(f.scheduled_flights) FILTER (WHERE f.bad_weather = 'no') >= 1000
   AND SUM(f.scheduled_flights) FILTER (WHERE f.bad_weather = 'yes') >= 1000;


-- 1. Each airport's airlines on bad-weather days, best (lowest delay rate) first,
--    with the good-weather rates and the change in percentage points.
SELECT
    airport,
    RANK() OVER (PARTITION BY airport ORDER BY bad_delay_rate) AS delay_rank,
    airline_name,
    bad_flights,
    ROUND(100 * bad_delay_rate, 1) AS bad_delay_pct,
    ROUND(100 * good_delay_rate, 1) AS good_delay_pct,
    ROUND(100 * (bad_delay_rate - good_delay_rate), 1) AS delay_change_pts,
    ROUND(100 * bad_cancel_rate, 2) AS bad_cancel_pct,
    ROUND(100 * good_cancel_rate, 2) AS good_cancel_pct
FROM q3_rates
ORDER BY airport, delay_rank;


-- 2. Best and worst airline at each airport on bad-weather days, by delay rate
--    and by cancellation rate.
SELECT
    airport,
    COUNT(*) AS airlines_ranked,
    (ARRAY_AGG(airline_name ORDER BY bad_delay_rate))[1] AS lowest_delay,
    ROUND(100 * MIN(bad_delay_rate), 1) AS lowest_delay_pct,
    (ARRAY_AGG(airline_name ORDER BY bad_delay_rate DESC))[1] AS highest_delay,
    ROUND(100 * MAX(bad_delay_rate), 1) AS highest_delay_pct,
    (ARRAY_AGG(airline_name ORDER BY bad_cancel_rate))[1] AS lowest_cancel,
    ROUND(100 * MIN(bad_cancel_rate), 2) AS lowest_cancel_pct,
    (ARRAY_AGG(airline_name ORDER BY bad_cancel_rate DESC))[1] AS highest_cancel,
    ROUND(100 * MAX(bad_cancel_rate), 2) AS highest_cancel_pct
FROM q3_rates
GROUP BY airport
ORDER BY airport;


-- 3. Airlines ranked at three or more airports: how often they are in the best
--    half on bad-weather days, and their average rank position (0 = best, 1 = worst).
SELECT
    airline_name,
    COUNT(*) AS airports,
    SUM(CASE WHEN pos <= 0.5 THEN 1 ELSE 0 END) AS airports_in_best_half,
    ROUND(AVG(pos)::NUMERIC, 2) AS avg_position
FROM (
    SELECT airline_name,
           PERCENT_RANK() OVER (PARTITION BY airport ORDER BY bad_delay_rate) AS pos
    FROM q3_rates
) AS ranked
GROUP BY airline_name
HAVING COUNT(*) >= 3
ORDER BY avg_position;


-- 4. How much worse each airport gets in bad weather, all airlines together.
SELECT
    airport,
    ROUND(100.0 * SUM(late_departures) FILTER (WHERE bad_weather = 'no')
          / SUM(non_cancelled_flights) FILTER (WHERE bad_weather = 'no'), 1) AS good_delay_pct,
    ROUND(100.0 * SUM(late_departures) FILTER (WHERE bad_weather = 'yes')
          / SUM(non_cancelled_flights) FILTER (WHERE bad_weather = 'yes'), 1) AS bad_delay_pct,
    ROUND(100.0 * SUM(cancelled_flights) FILTER (WHERE bad_weather = 'no')
          / SUM(scheduled_flights) FILTER (WHERE bad_weather = 'no'), 2) AS good_cancel_pct,
    ROUND(100.0 * SUM(cancelled_flights) FILTER (WHERE bad_weather = 'yes')
          / SUM(scheduled_flights) FILTER (WHERE bad_weather = 'yes'), 2) AS bad_cancel_pct
FROM serving.fact_airport_airline_day
WHERE bad_weather IN ('yes', 'no')
GROUP BY airport
ORDER BY airport;
