# Q3: Which airlines do best in the same weather at the same airport?

**Owner:** Sowmya · **Issue:** [#104](https://github.com/MehulPardeshi/de-group5-project/issues/104)

**Question:** Under similar weather at the same airport, which airlines have the lowest delay and cancellation rates?

**Data:** `serving.fact_airport_airline_day` (#23), the six study airports (ATL, DEN, DFW, JFK, ORD, PIT), Jan 2025 – Aug 2026. "Same weather" means the same airport on days with the same `bad_weather` flag (#76). Every airline at an airport shares that day's flag, so airlines are compared on the same days.

**How the rates are worked out:** delay rate = departures 15+ minutes late ÷ non-cancelled flights; cancellation rate = cancelled ÷ scheduled flights (#76). Counts are added up before dividing, so a busy day counts more than a quiet one. An airline is ranked at an airport only if it has **at least 1,000 flights there on bad-weather days and on good-weather days**. At a 20% delay rate, that keeps the margin of error near ±2.5 points. 52 of the 66 airport-airline pairs pass.

## Answer

**Delta, United and Republic have the lowest delay rates in bad weather.** Each is in the better half of its airport's ranking at every airport where it is ranked: Delta at all 6, United at 5, Republic at 4. At the other end, **Southwest, JetBlue, PSA and Frontier** are usually in the worse half.

| Airport | Airlines ranked | Lowest delay rate (bad weather) | Highest delay rate (bad weather) | Lowest cancellation rate (bad weather) |
| --- | ---: | --- | --- | --- |
| ATL | 11 | United 23.6% | Frontier 46.3% | Alaska 1.22% |
| DEN | 7 | Delta 24.2% | Southwest 42.7% | United 0.66% |
| DFW | 9 | United 27.5% | American 43.1% | Alaska 1.97% |
| JFK | 6 | American 19.9% | JetBlue 31.5% | Frontier 2.79% |
| ORD | 11 | Republic 24.7% | PSA 43.1% | United 1.89% |
| PIT | 8 | Republic 15.7% | Southwest 24.6% | Allegiant 0.82% |

![Delay rate by airline at each airport](q3_delay_by_airline.png)

**Bad weather makes every airline worse.** Across the six airports, the delay rate rises from 15.6–25.7% on good days to 20.7–36.8% on bad days, and the cancellation rate rises 2.5 to 6 times (DFW: 1.11% to 6.58%). The question is which airlines hold up best, not which avoid it.

**The best airline on delays is not always the best on cancellations.** Regional airlines (Envoy, PSA, Republic and SkyWest, which fly smaller planes for American, Delta and United) cancel **5.5%** of flights on bad-weather days, against **2.9%** for mainline and low-cost airlines. At 4 of the 6 airports, the airline with the highest bad-weather cancellation rate is a regional one (PSA at ATL, DFW and ORD: 8.1–11.4%; Republic at JFK: 7.9%). Republic has the lowest delay rate at ORD and PIT, but cancels 5–8% of its flights in bad weather. A cancelled flight doesn't count in the delay rate, so heavy cancelling can make an airline's delay rate look better than the experience of its passengers.

![Cancellation rate by airline at each airport](q3_cancel_by_airline.png)

**The biggest airline at a hub often does worse there.** American is the worst on delays at its DFW hub (43.1%) but the best at JFK (19.9%). Southwest is the worst at DEN, where it is the second-largest airline. A likely reason: hub airlines run tight connecting schedules, so one late plane affects many flights. Delta at its ATL hub is the exception: third of 11, despite flying 180,000 flights on bad-weather days.

**Taking both together,** United and Delta are the most consistent: low delay rates, and a cancellation rate below their airport's average at every airport where they are ranked (United at DEN: 27.6% delayed, 0.66% cancelled in bad weather).

## What it means for the wider problem

Weather hits every airline, but not equally. At the same airport on the same bad days, the gap between the best and worst airline is 9 to 23 points on delays. That gap comes from how airlines run their operations, not from the weather itself, which fits Q1: most delay comes from airline and knock-on causes. For a traveller, the airline matters most at busy hubs in bad weather, and it is worth checking cancellations as well as delays.

## Limitations

- **"Bad weather" is one daily flag per airport.** It doesn't tell a light snow day from a blizzard, or say what time of day the weather hit. Airlines with more evening flights may face different conditions.
- **Departures only.** Rates are for flights leaving the airport. Weather at the destination isn't included.
- **Cancellations hide delays.** Cancelled flights are left out of the delay rate (#76), so an airline that cancels more can look better on delays.
- **Regional airlines fly for the big airlines.** Envoy, PSA, Republic and SkyWest operate flights sold as American, Delta or United. The marketing airline may decide which flights to cancel.
- **Small airlines are left out.** 14 airport-airline pairs have fewer than 1,000 flights in a weather group (for example Hawaiian at JFK and Allegiant at DEN) and are not ranked.
- **Unknown weather days are left out.** 12 dates had no weather reading at one or more of the airports (0.45% of flights).
- **No route or aircraft adjustment.** Airlines fly different routes and planes, which also affect delays.

## Files and how to run

| File | What it does |
| --- | --- |
| `q3.sql` | The four queries behind the numbers above |
| `make_charts.py` | Builds the two charts from the serving tables |
| `q3_delay_by_airline.png`, `q3_cancel_by_airline.png` | The charts: delay and cancellation rates by airline at each airport, bad vs good weather |

```bash
docker compose exec -T postgres psql -U de -d de_group5 < analysis/q3_airlines_same_weather/q3.sql
.venv/bin/python analysis/q3_airlines_same_weather/make_charts.py
```
