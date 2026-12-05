# NOAA Storm Events

**Owner:** Joshua · **Issue:** [#49](https://github.com/MehulPardeshi/de-group5-project/issues/49) · **Stored in:** PostgreSQL `raw.storm_events_details`

## Status: raw load, profiling and first cleaning done ([PR #83](https://github.com/MehulPardeshi/de-group5-project/pull/83))

- Two yearly files, **136,656 Storm Events records**, covering January 1, 2025 through August 31, 2026. The latest 2026 file includes 8,489 August records.
- `clean.storm_events` is built by `clean.sql`; quality issues are recorded in `docs/data_quality_log.md`; source details are in `notes.md`.
- `integrated.airport_daily_severe_weather` contains 2,432 airport-day rows for ORD, DEN, ATL and DFW (608 days each). Severe days: ATL 147, DEN 31, DFW 101, ORD 77.

**Milestone 2:** done and submitted. **Milestone 3:** daily severe-weather flag for ORD, DEN, ATL and DFW ([#100](https://github.com/MehulPardeshi/de-group5-project/issues/100)), then Q4 ([#105](https://github.com/MehulPardeshi/de-group5-project/issues/105)).

## Files in this folder


| File | What goes in it |
| --- | --- |
| `ingest.py` (or a notebook) | Downloads or reads the source and loads it into raw storage |
| `raw.sql` | Creates the raw table, with no constraints that could drop rows |
| `profile.sql` | Quality checks on the raw table (missing values, duplicates, bad formats). Results go in `docs/data_quality_log.md` |
| `clean.sql` | Builds the cleaned table in the `clean` schema from the raw one |
| `notes.md` | Source URL, download date, files, size, row count, columns |
| `daily_severe_weather.sql` | Builds the daily county and forecast-zone Storm Events flags in integrated.airport_daily_severe_weather |

Never commit the data files or passwords. Downloads go in the top-level `data/` folder, which git ignores.

## Run
Run after the Storm Events raw and clean tables and `integrated.airport_bridge` have been built:
```bash
docker compose exec -T postgres psql -U de -d de_group5 -v ON_ERROR_STOP=1 < pipeline/storm_events/daily_severe_weather.sql
```
