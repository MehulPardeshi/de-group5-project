-- Q1 (#102): What share of flight delays are caused by weather, compared with
-- airline, airport or air-traffic causes?
-- Reads only from the serving tables (#23). All US airports in the BTS data,
-- Jan 2025 - Aug 2026. Delay causes are BTS's split of each late arrival
-- (15+ minutes) into five causes, in minutes.

-- 1. Overall share of delay minutes by cause.
SELECT cause, minutes, ROUND(100.0 * minutes / SUM(minutes) OVER (), 1) AS pct
FROM (
    SELECT 'Late-arriving aircraft' AS cause, SUM(late_aircraft_delay_min) AS minutes FROM serving.fact_airport_day
    UNION ALL SELECT 'Airline (carrier)', SUM(carrier_delay_min) FROM serving.fact_airport_day
    UNION ALL SELECT 'Air traffic system (NAS)', SUM(nas_delay_min) FROM serving.fact_airport_day
    UNION ALL SELECT 'Extreme weather', SUM(weather_delay_min) FROM serving.fact_airport_day
    UNION ALL SELECT 'Security', SUM(security_delay_min) FROM serving.fact_airport_day
) AS causes
ORDER BY minutes DESC;

-- 2. Share by month: extreme weather alone, and weather plus NAS as an upper
--    bound (BTS counts non-extreme weather inside NAS, without saying how much).
SELECT d.year_month,
       ROUND(100.0 * SUM(f.weather_delay_min) / SUM(f.total_cause_delay_min), 1) AS weather_pct,
       ROUND(100.0 * (SUM(f.weather_delay_min) + SUM(f.nas_delay_min)) / SUM(f.total_cause_delay_min), 1) AS weather_plus_nas_pct
FROM serving.fact_airport_day AS f
JOIN serving.dim_date AS d USING (flight_date)
GROUP BY d.year_month
ORDER BY d.year_month;

-- 3. Extreme-weather share at the six study airports.
SELECT f.airport,
       SUM(f.scheduled_flights) AS flights,
       ROUND(100.0 * SUM(f.weather_delay_min) / SUM(f.total_cause_delay_min), 1) AS weather_pct
FROM serving.fact_airport_day AS f
JOIN serving.dim_airport AS a USING (airport)
WHERE a.study_airport
GROUP BY f.airport
ORDER BY weather_pct DESC;
