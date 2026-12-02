-- Q2: read only the team's final serving table for the six study airports.
-- An airport-day has a weather-attributed delay when weather_delay_min > 0.
SELECT airport, bad_weather,
       COUNT(*) AS airport_days,
       COUNT(*) FILTER (WHERE weather_delay_min > 0) AS days_with_weather_delay,
       SUM(weather_delay_min) AS weather_delay_minutes,
       SUM(scheduled_flights) AS scheduled_flights,
       SUM(non_cancelled_flights) AS non_cancelled_flights
FROM serving.fact_airport_day
WHERE airport IN ('ATL', 'DEN', 'DFW', 'JFK', 'ORD', 'PIT')
  AND flight_date BETWEEN DATE '2025-01-01' AND DATE '2026-08-31'
GROUP BY airport, bad_weather
ORDER BY airport, bad_weather;
