# Q4: how fast do ORD, DEN and ATL recover after severe weather?

Part of #105 (owner: Joshua). Files in this folder:

| File | What it is |
|---|---|
| `q4.sql` | PostgreSQL query reading only from the `serving` tables (same logic; check its output matches `q4_summary.csv`) |
| `make_charts.py` | Same logic on the two CSV exports; writes the tables and the chart below |
| `q4_recovery.png` | Chart: median days to recover, per airport |
| `q4_summary.csv`, `q4_episodes.csv` | Results per airport and one row per episode |

## Short answer

> After a severe-weather day, DEN gets back to normal fastest: a median of 2 days to be within 5 percentage points of its usual delay rate for 2 days in a row. ORD takes 3 days and ATL takes 5. With the strict 1-point rule recovery takes much longer (ORD 7 days, DEN 17, ATL 17), so the answer depends heavily on how close to "usual" counts as normal. Counting Drought, Heat and Excessive Heat as severe changes nothing at DEN and ORD and only matters at ATL under the 1-point rule (17 vs 22 days).

## How it was measured

- **Data:** `fact_airport_day_study_airports` and `airport_month_usual` from the serving tables, refreshed after Storm Events August 2026 was loaded. Daily data runs to Aug 31, 2026.
- **Usual:** median delay rate on non-bad-weather days, same airport, same year and month (agreed definition, #76).
- **Recovered:** the first 2 days in a row within 5 percentage points of usual. The 1-point version is the sensitivity check.
- **Days to recover:** days from the last severe-weather day of an episode to the first day of that 2-day run. 1 means back to normal the next day.
- **Episode:** a run of severe days. If a new severe day arrives before the airport has recovered, it extends the same episode rather than starting a new one.
- **Main analysis:** Drought, Heat and Excessive Heat (`storm_event_types`) do not count as severe weather, because they rarely disrupt flights. The **all-event version** is shown as the comparison.

## Results

Median days to recover (recovered episodes only). "Open" = not recovered yet on Aug 31, 2026.

| Rule | Version | Airport | Episodes | Open | Median days | Mean days | Recovered within 3 days |
|---|---|---|---|---|---|---|---|
| 5 points | Main | ORD | 32 | 0 | 3 | 3.6 | 69% |
| 5 points | Main | DEN | 19 | 0 | 2 | 3.7 | 63% |
| 5 points | Main | ATL | 7 | 0 | 5 | 4.7 | 43% |
| 5 points | All events | ORD | 32 | 0 | 3 | 3.6 | 69% |
| 5 points | All events | DEN | 19 | 0 | 2 | 3.7 | 63% |
| 5 points | All events | ATL | 9 | 0 | 5 | 4.8 | 44% |
| 1 point | Main | ORD | 10 | 1 | 7 | 7.8 | 30% |
| 1 point | Main | DEN | 10 | 1 | 17 | 18.7 | 20% |
| 1 point | Main | ATL | 5 | 0 | 17 | 16.2 | 40% |
| 1 point | All events | ORD | 10 | 1 | 7 | 7.8 | 30% |
| 1 point | All events | DEN | 10 | 1 | 17 | 18.7 | 20% |
| 1 point | All events | ATL | 6 | 0 | 22 | 25.0 | 33% |

The two open episodes (one at ORD, one at DEN) only occur under the 1-point rule. Counting them at the days observed so far barely changes the DEN median (16.5 instead of 17), and ORD stays at 7 (`median_days_lower_bound` in `q4_summary.csv`).

![Days to recover](q4_recovery.png)

## Missing storm data

- Storm Events for August 2026 was published on Nov 19 and is loaded, so the data now runs to Aug 31.
- A recovery still running on Aug 31 counts as **not recovered yet**. It is reported separately (the "open" count on the chart) and is never dropped or given an invented recovery time. Because of this the median of recovered episodes can be too low, so `median_days_lower_bound` (still-running episodes counted at the days observed so far) is also in the summary.
- Days with no usual rate, or no delay rate, cannot count as normal. In this export ORD, DEN and ATL have no missing days from Jan 1, 2025 to Aug 31, 2026.

## Limitations

- Few episodes: ATL has only 5-9 episodes and DEN and ORD 10 under the 1-point rule, so one or two events can move a median a lot.
- Episodes chain together: a new severe day before recovery extends the same episode. This is why the strict 1-point rule gives fewer, longer episodes (ATL's longest took 40 days), and why 1-point times are far larger than 5-point times.
- The 1-point rule is very strict for noisy daily data, because normal day-to-day swings in delay rate are often bigger than 1 point. The long 1-point times partly reflect that noise and not slow recovery.
- "Usual" is the median on non-bad-weather days, so it was already built without the weather days, including Drought and Heat days that the main version no longer treats as severe.
- Delay rate also reacts to causes other than weather (airline problems, air-traffic control, holidays), so recovery time is not purely a weather effect.
- Storm Events records are by county or forecast zone, matched to airports through the bridge table, so a storm near but outside the airport's area is missed.
- ORD, DEN and ATL only; the other airports in the export are not used.

## How to run

```
python make_charts.py --data-dir <folder with the two CSVs>
```

CSVs are not committed (`data/` only, per team rules).

## Acknowledgment

SQL, Python and README were drafted with help from Claude (AI use confirmed as allowed by the professor) and reviewed, run and edited by Joshua.
