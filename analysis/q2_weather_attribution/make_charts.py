"""Plot Q2 day and minute shares from the team's serving-table CSV export."""

import argparse
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', type=Path, required=True)
    args = parser.parse_args()
    with args.csv.open(newline='') as source:
        rows = list(csv.DictReader(source))
    airports = {'ATL', 'DEN', 'DFW', 'JFK', 'ORD', 'PIT'}
    if len(rows) != 3648 or len({(r['airport'], r['flight_date']) for r in rows}) != 3648:
        raise ValueError('Expected 3,648 unique airport-days')
    if Counter(r['airport'] for r in rows) != Counter(dict.fromkeys(airports, 608)):
        raise ValueError('Expected 608 days for each study airport')
    days, minutes = Counter(), Counter()
    for row in rows:
        flag = row['bad_weather']
        if flag not in {'yes', 'no', 'unknown'}:
            raise ValueError(f'Unexpected weather classification: {flag}')
        value = Decimal(row['weather_delay_min'])
        if not value.is_finite() or value < 0:
            raise ValueError('Weather-delay minutes must be finite and nonnegative')
        if value > 0:
            days[flag] += 1
        minutes[flag] += value

    output = Path(__file__).parent / 'charts'
    output.mkdir(exist_ok=True)
    labels = ['Met the rule (Yes)', 'Below the rule (No)', 'Unknown']
    colors = ['#14747B', '#CE7C47', '#8C949B']
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12})
    for counts, title, subtitle, filename, unit in [
        (days, 'Weather classifications on days with weather-attributed delays',
         'Each airport-day counts once when weather_delay_min > 0.',
         'q2_weather_delay_day_share.png', 'airport-days'),
        (minutes, 'Weather classifications and weather-delay minutes',
         'BTS weather_delay_min, summed across the six study airports.',
         'q2_weather_delay_minute_share.png', 'minutes'),
    ]:
        values = [float(counts[k]) for k in ['yes', 'no', 'unknown']]
        total = sum(values)
        fig, ax = plt.subplots(figsize=(11, 5.8))
        fig.subplots_adjust(left=.25, right=.76, top=.72, bottom=.24)
        ax.barh(range(3), [v / total * 100 for v in values], color=colors, height=.5)
        ax.set_yticks(range(3), labels)
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.set_xticks([0, 25, 50, 75, 100], ['0%', '25%', '50%', '75%', '100%'])
        ax.set_xlabel(f'Share of all weather-delay {unit}')
        ax.set_axisbelow(True)
        ax.grid(axis='x', color='#E5E8EA')
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.tick_params(axis='both', length=0, pad=10)
        for i, value in enumerate(values):
            ax.text(103, i, f'{value:,.0f}  ({value / total * 100:.1f}%)',
                    va='center', ha='left', clip_on=False, fontsize=12)
        fig.text(.05, .94, title, fontsize=17, weight='bold', va='top')
        fig.text(.05, .85, subtitle, fontsize=11, color='#53616A')
        fig.text(.05, .10,
                 f'Total: {total:,.0f} {unit}. Unknown remains in the denominator.\n'
                 'ATL, DEN, DFW, JFK, ORD, PIT · Jan 2025–Aug 2026\n'
                 'Source: team serving-table CSV. Daily origin-weather comparison; not a causal estimate.',
                 fontsize=10, color='#53616A', va='top')
        fig.savefig(output / filename, dpi=200, facecolor='white')
        plt.close(fig)
        print(filename, dict(counts))


if __name__ == '__main__':
    main()
