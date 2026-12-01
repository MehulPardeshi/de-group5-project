# Serving tables

**Owner:** Mehul · **Issue:** [#23](https://github.com/MehulPardeshi/de-group5-project/issues/23) · **Stored in:** PostgreSQL `serving` schema

The tables the four research questions are answered from. `serving.sql` builds them from the `integrated` layer after a full rebuild of the database on one machine (run order in [pipeline/README.md](../README.md)). The analysis queries in [analysis/](../../analysis) read only from these tables.

## Run

```bash
docker compose exec -T postgres psql -U de -d de_group5 -v ON_ERROR_STOP=1 < pipeline/serving/serving.sql
```

It runs in one transaction and reruns cleanly. It stops with an error, keeping nothing, if:
- the flight totals in either fact table are not exactly 11,730,351
- the six study airports don't have all 3,648 airport-days, each with a weather flag
- no severe-weather flags join for the four busiest airports
- `airport_month_usual` doesn't have 120 rows (6 airports × 20 months)

## Tables (a small star schema)

| Table | Grain | Rows (Nov 30 build) | Used by |
| --- | --- | ---: | --- |
| `dim_airport` | one row per origin airport in BTS, with name, city, state, coordinates, and the station, county and zone for the six study airports | 361 | all |
| `dim_date` | one row per day, Jan 1, 2025 – Aug 31, 2026, with year, month and weekday | 608 | all |
| `fact_airport_day` | airport × day: flights, cancellations, late departures, delay and cancellation rates, minutes for each delay cause, `bad_weather` (six study airports) and `severe` (four busiest airports) | 202,872 | Q1, Q2, Q4 |
| `fact_airport_airline_day` | airport × airline × day: the same rates, weather-delay minutes and `bad_weather` | 816,338 | Q3 |
| `airport_month_usual` | airport × month: the "usual" delay and cancellation rates, the median on non-bad-weather days (#76) | 120 | Q4 |

Both fact tables have foreign keys to `dim_airport` and `dim_date`.

Weather columns are NULL where we have no data: `bad_weather` is filled only for ATL, DEN, DFW, JFK, ORD and PIT, and `severe` only for ORD, DEN, ATL and DFW, for the days the Storm Events table covers.

## Which question uses what

| Question | Tables and columns |
| --- | --- |
| Q1: share of delay by cause | `fact_airport_day`, all airports: the five `*_delay_min` columns and `total_cause_delay_min` |
| Q2: was the weather really bad? | `fact_airport_day`, study airports: `weather_delay_min` with `bad_weather` and the trigger columns |
| Q3: airlines in the same weather | `fact_airport_airline_day`, study airports: rates by `airline` on `bad_weather` = yes vs no |
| Q4: recovery after severe weather | `fact_airport_day` (`severe`, `delay_rate`, `cancellation_rate`) joined to `airport_month_usual` on airport and month |

## Nov 30 build

| Airport | Days | Bad-weather days | Severe days |
| --- | ---: | ---: | ---: |
| ATL | 608 | 273 | 147 |
| DEN | 608 | 267 | 28 |
| DFW | 608 | 196 | 80 |
| JFK | 608 | 290 | — |
| ORD | 608 | 280 | 73 |
| PIT | 608 | 283 | — |

Severe days come from the current draft of #100, which ends Jul 31, 2026. Once that PR moves its end date to Aug 31 (the August reload), rerun `serving.sql`.

Two of the 361 BTS airports have no OurAirports name: PBI (OurAirports now lists Palm Beach International under the code DJT) and PPG (American Samoa isn't in the clean table's territory list). Neither is a study airport. Both are in the quality log.

Never commit data. CSV exports for teammates go in the team Drive.
