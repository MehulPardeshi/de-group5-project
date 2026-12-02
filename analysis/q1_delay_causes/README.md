# Q1: How much flight delay is caused by weather?

**Owner:** Mehul · **Issue:** [#102](https://github.com/MehulPardeshi/de-group5-project/issues/102)

**Question:** What share of flight delays are caused by weather, compared with airline, airport or air-traffic causes?

**Data:** `serving.fact_airport_day` (#23), all US airports in the BTS data, Jan 2025 – Aug 2026. For every flight that arrives 15 or more minutes late, BTS splits the delay into five causes, in minutes. Across the period that is 192.5 million delay minutes.

## Answer

**Extreme weather directly causes 6.4% of delay minutes.** Most delay comes from airline operations: late-arriving aircraft (39.5%) and the airline's own causes (32.6%) together make up 72%. The air traffic system (NAS) accounts for 21.3%.

| Cause | Delay minutes | Share |
| --- | ---: | ---: |
| Late-arriving aircraft | 76,114,549 | 39.5% |
| Airline (carrier) | 62,812,624 | 32.6% |
| Air traffic system (NAS) | 41,004,513 | 21.3% |
| Extreme weather | 12,283,605 | 6.4% |
| Security | 270,165 | 0.1% |

![Delay minutes by cause](q1_cause_share.png)

**Weather's share is seasonal.** It is highest in January (9.1% in 2025, 9.6% in 2026) and lowest in October 2025 (3.3%).

**Upper bound.** BTS counts non-extreme weather (such as low clouds or moderate rain that slow air traffic) inside NAS, without saying how much. If all NAS delay were weather, weather's share would be 27.7% overall (24.4% to 32.8% by month). So the true weather share lies between 6.4% and 27.7%. Either way, weather is a minority of delay.

![Weather's monthly share](q1_weather_share_by_month.png)

**At our six study airports,** the extreme-weather share ranges from 3.7% (JFK) to 9.1% (ORD):

| Airport | Flights | Extreme-weather share |
| --- | ---: | ---: |
| ORD | 573,580 | 9.1% |
| DFW | 525,000 | 8.8% |
| ATL | 525,113 | 6.7% |
| PIT | 71,438 | 5.4% |
| DEN | 531,750 | 4.6% |
| JFK | 172,496 | 3.7% |

## What it means for the wider problem

Weather is often blamed for delay, but in BTS's own attribution it directly causes a small share. Operational causes, especially delays that carry over from an aircraft's earlier flight, dominate. That makes Q2 important: when BTS *does* blame weather, was the weather actually bad?

## Limitations

- **NAS hides some weather.** The real weather share lies between 6.4% and 27.7%. BTS doesn't publish the split.
- **Knock-on effects.** A weather delay early in the day can show up later as "late-arriving aircraft", which BTS doesn't trace back to weather.
- **Only late arrivals count.** Causes are recorded only for flights 15+ minutes late. Cancellations aren't included here.
- **Self-reported.** Airlines assign the cause codes.
- **Southwest's causes don't always add up.** For 147 Southwest flights the cause minutes are 31,390 minutes short of the arrival delay in total (49 to 820 minutes each). We kept them as reported. That is about 0.02% of all delay minutes, so the shares don't change.
- **Attributed to the origin airport.** The serving table adds each flight's cause minutes to the airport it left from.

## Files and how to run

| File | What it does |
| --- | --- |
| `q1.sql` | The three queries behind the tables above |
| `make_charts.py` | Builds the two charts from the serving tables |
| `q1_cause_share.png`, `q1_weather_share_by_month.png` | The charts |

```bash
docker compose exec -T postgres psql -U de -d de_group5 < analysis/q1_delay_causes/q1.sql
.venv/bin/python analysis/q1_delay_causes/make_charts.py
```
