-- Q4: after a severe-weather day, how many days do ORD, DEN, ATL and DFW take to get back to normal?
-- Reads only from the serving tables (PostgreSQL). Same logic as make_charts.py.
--
-- Definitions (#76 / #105):
--   usual     = median delay rate on non-bad-weather days, same airport, same year and month
--   recovered = first 2 days in a row within the threshold of usual (5 points main, 1 point sensitivity)
--   main      = Drought, Heat and Excessive Heat do not count as severe; all = every event type counts
-- Missing storm data: an episode with no recovery by the last day in the data (Aug 31, 2026)
--   is reported as "not recovered yet", not dropped.
--
-- Tables and columns used:
--   serving.fact_airport_day: airport, flight_date, delay_rate, severe, storm_event_types (array like {Hail,"Excessive Heat"})
--   serving.airport_month_usual: airport, year_month ('2025-01'), usual_delay_rate
-- Rates are fractions (0.05 = 5 points).
-- "Within the threshold" allows a tiny tolerance (1e-9), as make_charts.py does, so a gap of exactly 1.00 point is not lost to floating-point rounding.
-- Run: docker compose exec -T postgres psql -U de -d de_group5 < analysis/q4_recovery/q4.sql
-- Checked Dec 7, 2026: the output matches make_charts.py exactly for all four airports and all four scenarios.

WITH scenarios(scenario, exclude_minor, thr) AS (
    VALUES ('main_5pt', TRUE,  0.05),
           ('main_1pt', TRUE,  0.01),
           ('all_5pt',  FALSE, 0.05),
           ('all_1pt',  FALSE, 0.01)
),

data_end AS (
    SELECT MAX(flight_date) AS last_day
    FROM serving.fact_airport_day
    WHERE airport IN ('ORD', 'DEN', 'ATL', 'DFW')
),

days AS (   -- one row per scenario, airport and day
    SELECT s.scenario,
           f.airport,
           f.flight_date,
           (COALESCE(f.severe, FALSE)
            AND (NOT s.exclude_minor
                 OR EXISTS (SELECT 1
                            FROM unnest(string_to_array(trim(both '{}' from f.storm_event_types::text), ',')) AS t(etype)
                            WHERE btrim(lower(replace(t.etype, '"', ''))) NOT IN ('', 'drought', 'heat', 'excessive heat')))
           ) AS is_severe,
           (u.usual_delay_rate IS NOT NULL
            AND ABS(f.delay_rate - u.usual_delay_rate) <= s.thr + 1e-9) AS is_normal
    FROM serving.fact_airport_day f
    CROSS JOIN scenarios s
    LEFT JOIN serving.airport_month_usual u
           ON u.airport = f.airport
          AND u.year_month::text = to_char(f.flight_date, 'YYYY-MM')
    WHERE f.airport IN ('ORD', 'DEN', 'ATL', 'DFW')
),

pairs AS (  -- a day that starts 2 normal, non-severe days in a row
    SELECT d.*,
           (NOT d.is_severe AND d.is_normal
            AND LEAD(d.flight_date) OVER w = d.flight_date + 1
            AND NOT LEAD(d.is_severe) OVER w
            AND LEAD(d.is_normal)  OVER w) AS starts_recovery
    FROM days d
    WINDOW w AS (PARTITION BY d.scenario, d.airport ORDER BY d.flight_date)
),

with_next AS (  -- first recovery start strictly after each day
    SELECT p.*,
           MIN(CASE WHEN p.starts_recovery THEN p.flight_date END)
               OVER (PARTITION BY p.scenario, p.airport ORDER BY p.flight_date
                     ROWS BETWEEN 1 FOLLOWING AND UNBOUNDED FOLLOWING) AS recovery_date
    FROM pairs p
),

episodes AS (   -- severe days that share a recovery date are one episode
    SELECT w.scenario,
           w.airport,
           w.recovery_date,
           MAX(w.flight_date) AS last_severe_day,
           (w.recovery_date IS NOT NULL) AS recovered,
           CASE WHEN w.recovery_date IS NOT NULL
                THEN w.recovery_date - MAX(w.flight_date) END AS days_to_recover,
           (SELECT last_day FROM data_end) - MAX(w.flight_date) AS days_observed
    FROM with_next w
    WHERE w.is_severe
    GROUP BY w.scenario, w.airport, w.recovery_date
)

SELECT scenario,
       airport,
       COUNT(*)                                             AS episodes,
       COUNT(*) FILTER (WHERE recovered)                    AS recovered,
       COUNT(*) FILTER (WHERE NOT recovered)                AS not_recovered_yet,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY days_to_recover)
                                                            AS median_days,
       ROUND(AVG(days_to_recover), 2)                       AS mean_days,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY COALESCE(days_to_recover, days_observed))
                                                            AS median_days_lower_bound,
       ROUND(COUNT(*) FILTER (WHERE recovered AND days_to_recover <= 3)::numeric
             / NULLIF(COUNT(*) FILTER (WHERE recovered OR days_observed >= 3), 0), 2)
                                                            AS share_recovered_within_3d
FROM episodes
GROUP BY scenario, airport
ORDER BY scenario, airport;
