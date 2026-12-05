# Q4: How fast do airports recover after severe weather?

**Owner:** Joshua  
**Issue:** #105

## Research question

After an acute severe-weather day, how many days do ORD, DEN, ATL and DFW take to return to their usual delay rate?

ATL and DFW are tied for third among the selected airports, separated by only 113 departures.

## Data

The analysis uses:
- `serving.fact_airport_day`
- `serving.airport_month_usual`

Analysis period: January 1, 2025 through August 31, 2026.

## Definitions

- Usual delay rate: the median delay rate on non-bad-weather days for the same airport and year-month.
- Recovered: the first two consecutive days within 5 percentage points of the usual delay rate.
- Sensitivity check: repeat using a 1-percentage-point threshold.
- Primary acute-weather definition: exclude Drought, Heat and Excessive Heat from the broad Storm Events flag. Compare with the all-event definition as a sensitivity check.

## Results

[Add the recovery results table here after running the analysis.]

## Charts

[Add your recovery chart or charts here.]

## Answer

[Write a short paragraph answering how long the four airports take to recover.]

## Limitations

[Explain missing storm data, slow-onset event exclusions, and any events not recovered by August 31, 2026.]

## Files

- `q4.sql`: SQL queries for the analysis.
- `make_charts.py`: creates the charts.
- `README.md`: findings, answer and limitations.
