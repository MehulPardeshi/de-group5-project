# Analysis

One folder per research question, one owner each. Due **Fri Dec 4** (umbrella issue [#24](https://github.com/MehulPardeshi/de-group5-project/issues/24)).

| Folder | Question | Owner | Issue | Status |
| --- | --- | --- | --- | --- |
| `q1_delay_causes/` | What share of flight delays are caused by weather, compared with airline, airport or air-traffic causes? | Mehul | [#102](https://github.com/MehulPardeshi/de-group5-project/issues/102) | ✅ Merged |
| `q2_weather_attribution/` | When a delay is attributed to weather, was the weather actually bad that day? | Henry | [#103](https://github.com/MehulPardeshi/de-group5-project/issues/103) | ✅ Approved (PR #125) |
| `q3_airlines_same_weather/` | Under similar weather at the same airport, which airlines have the lowest delay and cancellation rates? | Sowmya | [#104](https://github.com/MehulPardeshi/de-group5-project/issues/104) | ✅ Merged |
| `q4_recovery/` | After a severe-weather day, how many days do the busiest US airports (ORD, DEN, and ATL and DFW tied for third) take to get back to normal? | Joshua | [#105](https://github.com/MehulPardeshi/de-group5-project/issues/105) | Due Fri Dec 4 |

## Where to get the data

You don't need to rebuild the database. CSV exports of the serving tables (six study airports, Jan 2025 – Aug 2026) are in the team Drive folder **"DE Group 5 - serving table exports"**, shared with everyone's Andrew email. Never commit them.

| Question | File | Key columns |
| --- | --- | --- |
| Q2 (Henry) | `fact_airport_day_study_airports.csv` | `weather_delay_min`, `bad_weather`, the four `*_threshold_met` / flag columns |
| Q3 (Sowmya) | `fact_airport_airline_day_study_airports.csv` | `airline`, `delay_rate`, `cancellation_rate`, `bad_weather` |
| Q4 (Joshua) | `fact_airport_day_study_airports.csv` + `airport_month_usual.csv` | `severe`, `delay_rate`, `cancellation_rate`; usual rates by `airport` and `year_month` |

Column meanings: [pipeline/serving/README.md](../pipeline/serving/README.md). If you do have the full database, query the `serving` tables directly. [q1_delay_causes/](q1_delay_causes) is a finished example of the folder layout.

## What goes in your folder

- The query or script that answers the question, reading only from the `serving` tables ([#23](https://github.com/MehulPardeshi/de-group5-project/issues/23))
- 1–2 charts (PNG is fine) that answer the question. They don't need to be fancy.
- A short `README.md`: the answer in a few sentences, and its limitations

The agreed definitions (period, bad weather, severe weather, usual rates, recovery) are in [#76](https://github.com/MehulPardeshi/de-group5-project/issues/76). Never commit data files or query results exported as CSV.
