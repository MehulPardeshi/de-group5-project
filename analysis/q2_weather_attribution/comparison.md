# Q2 comparison and unknown days

Input: the team's `fact_airport_day_study_airports.csv` export of `serving.fact_airport_day`, covering ATL, DEN, DFW, JFK, ORD and PIT from January 1, 2025 through August 31, 2026.

A weather-delay airport-day has `weather_delay_min > 0`. Each airport and date counts once, regardless of how many flights were affected. Weather-delay minutes are summed separately.

| Weather classification | All airport-days | Days with weather-attributed delay | Weather-delay minutes |
| --- | ---: | ---: | ---: |
| Yes | 1,589 | 1,314 | 2,662,197 |
| No | 2,046 | 1,287 | 517,631 |
| Unknown | 13 | 9 | 1,854 |
| Total | 3,648 | 2,610 | 3,181,682 |

Of the 2,610 airport-days with weather-attributed delays, 1,314 met our bad-weather rule: 1,314 / 2,610 = 50.3%. Those days accounted for 2,662,197 / 3,181,682 = 83.7% of weather-delay minutes. So about half of the affected airport-days met the rule, but most weather-delay minutes were concentrated on those days.

I kept unknown as a separate category instead of treating it as no. There were 13 unknown airport-days; nine had weather-attributed delays. Both main percentages above include unknown in their denominators. For a known-weather-only comparison, the day-level share is 1,314 / (1,314 + 1,287) = 50.5%. That alternative excludes the nine affected unknown days and must be labelled separately.

These results compare BTS attribution with daily weather at the origin airport. A day below our thresholds can still have weather-related disruption elsewhere or at a specific flight time. The comparison does not establish whether an individual delay label was correct or whether weather caused a particular delay.
