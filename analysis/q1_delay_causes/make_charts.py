"""Q1 (#102): build the two charts from the serving tables.

Run from the repo root, with Docker running and the serving tables built:
    .venv/bin/python analysis/q1_delay_causes/make_charts.py
Writes q1_cause_share.png and q1_weather_share_by_month.png next to this file.
"""

import os
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import psycopg2
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
TEXT_2 = "#52514e"
GRID = "#e4e3de"
MUTED = "#b8b7b1"
BLUE = "#2a78d6"
ORANGE = "#eb6834"

CAUSES_SQL = """
SELECT cause, minutes, 100.0 * minutes / SUM(minutes) OVER () AS pct
FROM (
    SELECT 'Late-arriving aircraft' AS cause, SUM(late_aircraft_delay_min) AS minutes FROM serving.fact_airport_day
    UNION ALL SELECT 'Airline (carrier)', SUM(carrier_delay_min) FROM serving.fact_airport_day
    UNION ALL SELECT 'Air traffic system (NAS)', SUM(nas_delay_min) FROM serving.fact_airport_day
    UNION ALL SELECT 'Extreme weather', SUM(weather_delay_min) FROM serving.fact_airport_day
    UNION ALL SELECT 'Security', SUM(security_delay_min) FROM serving.fact_airport_day
) AS causes
ORDER BY minutes
"""

MONTHLY_SQL = """
SELECT d.year_month,
       100.0 * SUM(f.weather_delay_min) / SUM(f.total_cause_delay_min) AS weather_pct,
       100.0 * (SUM(f.weather_delay_min) + SUM(f.nas_delay_min)) / SUM(f.total_cause_delay_min) AS weather_plus_nas_pct
FROM serving.fact_airport_day AS f
JOIN serving.dim_date AS d USING (flight_date)
GROUP BY d.year_month
ORDER BY d.year_month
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
    ax.tick_params(colors=TEXT_2, labelsize=11, length=0)


def cause_chart(causes):
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200, facecolor=SURFACE)
    style(ax)
    colors = [BLUE if c == "Extreme weather" else MUTED for c in causes["cause"]]
    bars = ax.barh(causes["cause"], causes["pct"], color=colors, height=0.6)
    for bar, pct in zip(bars, causes["pct"]):
        ax.text(bar.get_width() + 0.6, bar.get_y() + bar.get_height() / 2,
                f"{pct:.1f}%", va="center", color=TEXT, fontsize=12)
    ax.set_xlim(0, 46)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_xlabel("Share of all delay minutes (%)", color=TEXT_2, fontsize=11)
    ax.tick_params(axis="y", labelsize=12, labelcolor=TEXT)
    fig.suptitle("Extreme weather causes 6.4% of delay minutes", x=0.02, ha="left",
                 color=TEXT, fontsize=16, fontweight="bold")
    ax.set_title("Delay minutes by cause, all US airports, Jan 2025 – Aug 2026 (BTS, 192.5 million minutes)",
                 loc="left", color=TEXT_2, fontsize=11, pad=10)
    fig.tight_layout()
    fig.savefig(HERE / "q1_cause_share.png", facecolor=SURFACE)
    plt.close(fig)


def monthly_chart(monthly):
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200, facecolor=SURFACE)
    style(ax)
    x = range(len(monthly))
    ax.plot(x, monthly["weather_plus_nas_pct"], color=ORANGE, linewidth=2,
            marker="o", markersize=5, label="Extreme weather + air traffic system (upper bound)")
    ax.plot(x, monthly["weather_pct"], color=BLUE, linewidth=2,
            marker="o", markersize=5, label="Extreme weather")
    last = len(monthly) - 1
    ax.text(last + 0.4, monthly["weather_plus_nas_pct"].iloc[-1], "Weather + NAS",
            va="center", color=TEXT, fontsize=11)
    ax.text(last + 0.4, monthly["weather_pct"].iloc[-1], "Extreme weather",
            va="center", color=TEXT, fontsize=11)
    for i, row in monthly.iterrows():
        if row["year_month"] in ("2025-01", "2026-01"):
            ax.annotate(f"{row['weather_pct']:.1f}%", (i, row["weather_pct"]),
                        textcoords="offset points", xytext=(0, 9), ha="center",
                        color=TEXT, fontsize=11)
    labels = [m if m.endswith(("-01", "-04", "-07", "-10")) else "" for m in monthly["year_month"]]
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_xlim(-0.5, last + 3.2)
    ax.set_ylim(0, 35)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.set_ylabel("Share of delay minutes (%)", color=TEXT_2, fontsize=11)
    ax.legend(loc="center left", bbox_to_anchor=(0.0, 0.52), frameon=False, fontsize=10,
              labelcolor=TEXT_2, ncol=2)
    fig.suptitle("Weather's share peaks in winter but stays a minority of delay", x=0.02, ha="left",
                 color=TEXT, fontsize=16, fontweight="bold")
    ax.set_title("Monthly share of delay minutes, all US airports, Jan 2025 – Aug 2026 (BTS)",
                 loc="left", color=TEXT_2, fontsize=11, pad=10)
    fig.tight_layout()
    fig.savefig(HERE / "q1_weather_share_by_month.png", facecolor=SURFACE)
    plt.close(fig)


def main():
    with connect() as conn:
        causes = pd.read_sql(CAUSES_SQL, conn)
        monthly = pd.read_sql(MONTHLY_SQL, conn)
    cause_chart(causes)
    monthly_chart(monthly)
    print(causes.sort_values("pct", ascending=False).round(1).to_string(index=False))
    print(f"Weather share by month: {monthly['weather_pct'].min():.1f}% to {monthly['weather_pct'].max():.1f}%")


if __name__ == "__main__":
    main()
