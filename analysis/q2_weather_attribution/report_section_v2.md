# Q2: When a delay is attributed to weather, was the weather bad?

I compared BTS weather-delay minutes with NOAA daily weather for six airports from January 2025 through August 2026.

Of the 2,610 airport-days with weather-attributed delays, 1,314 met our bad-weather rule, or 50.3%. Those days accounted for 83.7% of all weather-delay minutes. So, although only about half of the affected days met the rule, most delay minutes were concentrated on those days. I kept unknown weather separate and included it in both denominators.

I would not call the unmatched cases incorrect labels. Our weather data covers daily conditions at the departure airport, so it can miss weather at the destination, along the route, or at the actual flight time. A day below our thresholds can still have conditions that affect flights. This comparison shows agreement between the two measures; it does not establish what caused an individual delay.

## Why about 44% of airport-days met the rule

About 44% of airport-days met our bad-weather rule: 1,589 out of 3,648, or 43.6%.

The selected fog, thunder or freezing-rain flags contributed the most. They appeared on 1,341 airport-days, including 888 days that qualified through those flags alone. The rain cutoff of 12.7 mm was met on 233 days, the snow cutoff on 66, and the wind cutoff on 496.

These counts overlap. We used an OR rule, so a day with both rain and strong wind still counts only once for that airport. After removing overlap, the total is 1,589 airport-days.

The rule also counts a day when any qualifying condition occurs; it does not mean severe weather lasted all day. This helps explain why the percentage is relatively high. The exported flag combines fog, thunder and freezing rain, so I cannot separate their individual contributions from this CSV.

Source: the team’s fact_airport_day_study_airports.csv export of serving.fact_airport_day; ATL, DEN, DFW, JFK, ORD and PIT; January 1, 2025–August 31, 2026.
