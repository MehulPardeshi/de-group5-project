"""Q3 (#104): build the two charts from the serving tables.

Run from the repo root, with Docker running and the serving tables loaded:
    .venv/bin/python analysis/q3_airlines_same_weather/make_charts.py
Writes q3_delay_by_airline.png and q3_cancel_by_airline.png next to this file.
Uses the same rates, names and 1,000-flight minimum as q3.sql.

Both charts share one layout: a panel per study airport, airlines sorted best
(top) to worst, and two bars per airline - bad-weather days (blue) and
good-weather days (gray) - each labelled with its value.
"""

import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import psycopg2
from dotenv import load_dotenv
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
TEXT_2 = "#52514e"
GRID = "#e4e3de"
MUTED = "#b8b7b1"
BLUE = "#2a78d6"

# Airports paired by how many airlines are ranked there (11, 9 and 7 rows),
# so panels side by side are the same height and nothing is left empty.
LAYOUT = [("ORD", "ATL"), ("DFW", "PIT"), ("DEN", "JFK")]
REGIONAL = {"Envoy", "PSA", "Republic", "SkyWest"}
MIN_FLIGHTS = 1000
SOURCE = (f"Six study airports, Jan 2025 – Aug 2026. Airlines with {MIN_FLIGHTS:,}+ flights "
          "in each weather group. Sources: BTS on-time data, NOAA daily weather.")

RATES_SQL = """
SELECT
    airport,
    CASE airline
        WHEN 'AA' THEN 'American'   WHEN 'AS' THEN 'Alaska'    WHEN 'B6' THEN 'JetBlue'
        WHEN 'DL' THEN 'Delta'      WHEN 'F9' THEN 'Frontier'  WHEN 'G4' THEN 'Allegiant'
        WHEN 'HA' THEN 'Hawaiian'   WHEN 'MQ' THEN 'Envoy'     WHEN 'NK' THEN 'Spirit'
        WHEN 'OH' THEN 'PSA'        WHEN 'OO' THEN 'SkyWest'   WHEN 'UA' THEN 'United'
        WHEN 'WN' THEN 'Southwest'  WHEN 'YX' THEN 'Republic'  ELSE airline
    END AS airline_name,
    100.0 * SUM(late_departures) FILTER (WHERE bad_weather = 'no')
        / SUM(non_cancelled_flights) FILTER (WHERE bad_weather = 'no') AS good_delay_pct,
    100.0 * SUM(late_departures) FILTER (WHERE bad_weather = 'yes')
        / SUM(non_cancelled_flights) FILTER (WHERE bad_weather = 'yes') AS bad_delay_pct,
    100.0 * SUM(cancelled_flights) FILTER (WHERE bad_weather = 'no')
        / SUM(scheduled_flights) FILTER (WHERE bad_weather = 'no') AS good_cancel_pct,
    100.0 * SUM(cancelled_flights) FILTER (WHERE bad_weather = 'yes')
        / SUM(scheduled_flights) FILTER (WHERE bad_weather = 'yes') AS bad_cancel_pct
FROM serving.fact_airport_airline_day
WHERE bad_weather IN ('yes', 'no')
GROUP BY airport, airline
HAVING SUM(scheduled_flights) FILTER (WHERE bad_weather = 'no') >= %(min)s
   AND SUM(scheduled_flights) FILTER (WHERE bad_weather = 'yes') >= %(min)s
"""


def connect():
    load_dotenv()
    return psycopg2.connect(
        host=os.environ["PGHOST"],
        port=os.environ["PGPORT"],
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
    )


def style(ax):
    ax.set_facecolor(SURFACE)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=TEXT_2, labelsize=10.5, length=0)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def panel(ax, df, bad_col, good_col, xmax, fmt, mark_regional):
    """One airport: two bars per airline, best at the top, every bar labelled."""
    style(ax)
    df = df.sort_values(bad_col, ascending=False).reset_index(drop=True)
    h = 0.4
    y = df.index.to_series().astype(float)
    ax.barh(y + h / 2, df[bad_col], height=h, color=BLUE, edgecolor=SURFACE, linewidth=1.2)
    ax.barh(y - h / 2, df[good_col], height=h, color=MUTED, edgecolor=SURFACE, linewidth=1.2)
    pad = xmax * 0.012
    for yi, bad, good in zip(y, df[bad_col], df[good_col]):
        ax.text(bad + pad, yi + h / 2, fmt(bad), va="center", color=TEXT, fontsize=10,
                fontweight="bold")
        ax.text(good + pad, yi - h / 2, fmt(good), va="center", color=TEXT_2, fontsize=9)
    labels = [f"{n} ▲" if mark_regional and n in REGIONAL else n for n in df["airline_name"]]
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=11.5, color=TEXT)
    ax.set_ylim(-0.6, len(df) - 0.4)
    ax.set_xlim(0, xmax)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}%")


def bar_chart(rates, bad_col, good_col, xmax, fmt, title, subtitle, filename,
              mark_regional=False):
    counts = [max((rates["airport"] == a).sum() for a in pair) for pair in LAYOUT]
    fig, axes = plt.subplots(3, 2, figsize=(13, 15.5), dpi=200, facecolor=SURFACE,
                             gridspec_kw={"height_ratios": counts, "hspace": 0.32, "wspace": 0.38})
    for row, pair in zip(axes, LAYOUT):
        for ax, airport in zip(row, pair):
            panel(ax, rates[rates["airport"] == airport], bad_col, good_col, xmax, fmt,
                  mark_regional)
            n = (rates["airport"] == airport).sum()
            ax.set_title(f"{airport}", loc="left", color=TEXT, fontsize=15, fontweight="bold", pad=8)
            ax.set_title(f"{n} airlines ranked", loc="right", color=TEXT_2, fontsize=10, pad=10)

    fig.text(0.03, 0.975, title, ha="left", va="top", color=TEXT, fontsize=19, fontweight="bold")
    fig.text(0.03, 0.948, subtitle, ha="left", va="top", color=TEXT_2, fontsize=12)
    handles = [Patch(color=BLUE, label="Bad-weather days"),
               Patch(color=MUTED, label="Good-weather days")]
    if mark_regional:
        handles.append(Patch(color=SURFACE, label="▲  Regional airline (flies for American, Delta or United)"))
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.025, 0.93), ncol=len(handles),
               frameon=False, fontsize=11, labelcolor=TEXT_2, handlelength=1.4)
    fig.text(0.03, 0.012, SOURCE, ha="left", color=TEXT_2, fontsize=9.5)
    fig.subplots_adjust(left=0.12, right=0.97, top=0.875, bottom=0.05)
    fig.savefig(HERE / filename, facecolor=SURFACE)
    plt.close(fig)


def main():
    with connect() as conn, conn.cursor() as cur:
        cur.execute(RATES_SQL, {"min": MIN_FLIGHTS})
        cols = [c[0] for c in cur.description]
        rates = pd.DataFrame(cur.fetchall(), columns=cols)
    rates[cols[2:]] = rates[cols[2:]].astype(float)

    bar_chart(
        rates, "bad_delay_pct", "good_delay_pct", xmax=52, fmt=lambda v: f"{v:.0f}%",
        title="Delta, United and Republic have the lowest delay rates in bad weather",
        subtitle="Share of departures 15+ minutes late, by airline at each airport. Lowest on bad-weather days at the top.",
        filename="q3_delay_by_airline.png",
    )

    bar_chart(
        rates, "bad_cancel_pct", "good_cancel_pct", xmax=13.2, fmt=lambda v: f"{v:.1f}%",
        title="A regional airline cancels the most in bad weather at 4 of 6 airports",
        subtitle="Share of scheduled flights cancelled, by airline at each airport. Lowest on bad-weather days at the top.",
        filename="q3_cancel_by_airline.png", mark_regional=True,
    )
    print(f"{len(rates)} airport-airline pairs with {MIN_FLIGHTS:,}+ flights in each weather group")
    worst = rates.loc[rates.groupby("airport")["bad_cancel_pct"].idxmax(), ["airport", "airline_name"]]
    print("Highest bad-weather cancellation rate per airport:",
          ", ".join(f"{a} {n}{' (regional)' if n in REGIONAL else ''}" for a, n in worst.values))


if __name__ == "__main__":
    main()
