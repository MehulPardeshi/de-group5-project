# OurAirports

**Owner:** Mehul · **Issue:** [#50](https://github.com/MehulPardeshi/de-group5-project/issues/50) · **Stored in:** PostgreSQL `raw.ourairports_airports`

**Status:** raw load, profiling, `clean.airports` (with US territories) and quality log rows done ([#55](https://github.com/MehulPardeshi/de-group5-project/pull/55), [#57](https://github.com/MehulPardeshi/de-group5-project/pull/57)). **Milestone 3:** the airport bridge to weather stations, counties and zones is merged ([#98](https://github.com/MehulPardeshi/de-group5-project/issues/98), PR #116). Q1 uses it ([analysis/q1_delay_causes/](../../analysis/q1_delay_causes)).

**Run it** (from the repo root, with Docker running):
```bash
docker compose exec -T postgres psql -U de -d de_group5 < pipeline/ourairports/raw.sql      # 1. raw table
.venv/bin/python pipeline/ourairports/ingest.py                                            # 2. loads raw, checks 86,350 rows
docker compose exec -T postgres psql -U de -d de_group5 < pipeline/ourairports/profile.sql  # 3. quality checks
docker compose exec -T postgres psql -U de -d de_group5 < pipeline/ourairports/clean.sql    # 4. clean.airports (2,056 rows)
# Milestone 3, after clean.sql:
docker compose exec -T postgres psql -U de -d de_group5 < pipeline/ourairports/bridge.sql   # 5. integrated.airport_bridge
```

Files in this folder:

| File | What it does |
| --- | --- |
| `ingest.py` | Reads `data/ourairports/airports.csv` and loads it into `raw.ourairports_airports` (86,350 rows) |
| `raw.sql` | Creates the raw table, with no constraints that could drop rows |
| `profile.sql` | Quality checks on the raw table (missing values, duplicates, bad formats); results are in `docs/data_quality_log.md` |
| `clean.sql` | Builds `clean.airports`: US airports and territories with an IATA code, not closed (2,056 rows) |
| `bridge.sql` | Builds `integrated.airport_bridge`: each study airport's IATA code, NOAA station, state and county FIPS, and forecast zone (#98) |
| `notes.md` | Source URL, download date, file size, row count and columns |

Never commit the data files or passwords. Downloads go in the top-level `data/` folder, which git ignores.
