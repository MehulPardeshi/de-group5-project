# Q2: weather attribution and observed weather

Owner: Henry. Part of #103.

## Answer and limitations

I compared BTS weather-delay minutes with NOAA daily weather for six airports from January 2025 through August 2026.

Of the 2,610 airport-days with weather-attributed delays, 1,314 met our bad-weather rule, or 50.3%. Those days accounted for 83.7% of all weather-delay minutes. So, although only about half of the affected days met the rule, most delay minutes were concentrated on those days. I kept unknown weather separate and included it in both denominators.

I would not call the unmatched cases incorrect labels. Our weather data covers daily conditions at the departure airport, so it can miss weather at the destination, along the route, or at the actual flight time. A day below our thresholds can still have conditions that affect flights. This comparison shows agreement between the two measures; it does not establish what caused an individual delay.

## Files

- `q2.sql`: query using only `serving.fact_airport_day` for the six study airports.
- `comparison.md`: category totals and unknown-day denominators.
- `make_charts.py`: generates the two approved charts from the official serving CSV.
- `charts/q2_weather_delay_day_share.png`: airport-day comparison.
- `charts/q2_weather_delay_minute_share.png`: weather-delay minute comparison.
- `bad_weather_share.md`: explains the 43.6% share and overlapping triggers.
- `report_section_v2.md`: approved report section.
- `slides/Henry_Q2_approved_v2.pptx`: four approved slides with speaker notes.

## Run

Run `q2.sql` against the team database after the serving tables are built:

```sh
psql -v ON_ERROR_STOP=1 -f analysis/q2_weather_attribution/q2.sql
```

Use your existing database connection settings. To recreate the charts, install matplotlib in your Python environment and pass the official CSV path:

```sh
python analysis/q2_weather_attribution/make_charts.py --csv /path/to/fact_airport_day_study_airports.csv
```

The CSV must contain 3,648 unique airport-days, 608 for each of ATL, DEN, DFW, JFK, ORD and PIT. Query validation used the official CSV in a temporary PostgreSQL table; it did not alter the project tables. Unknown remains a separate category and is included in the main denominators. Raw data, CSVs and credentials stay out of GitHub.
