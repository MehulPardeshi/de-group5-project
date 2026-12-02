"""Draw the pipeline and star-schema diagrams for the slides and report (#23).

Run from the repo root (no database needed):
    .venv/bin/python docs/diagrams/make_diagrams.py
Writes pipeline.png and star_schema.png next to this file.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

HERE = Path(__file__).resolve().parent
SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
TEXT_2 = "#52514e"
GRID = "#e4e3de"
MUTED = "#efeee9"
BLUE = "#2a78d6"
BLUE_LIGHT = "#e3eefb"


def box(ax, x, y, w, h, title, lines=(), fill=MUTED, edge=GRID, title_color=TEXT, size=12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=fill, edgecolor=edge, linewidth=1.2))
    ax.text(x + w / 2, y + h - 0.28, title, ha="center", va="top", fontsize=size,
            fontweight="bold", color=title_color)
    for i, line in enumerate(lines):
        ax.text(x + w / 2, y + h - 0.72 - i * 0.36, line, ha="center", va="top",
                fontsize=size - 2.5, color=TEXT_2)


def arrow(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14,
                                 color=TEXT_2, linewidth=1.3))


def canvas(width, height):
    fig, ax = plt.subplots(figsize=(width, height), dpi=200, facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")
    return fig, ax


def pipeline():
    fig, ax = canvas(16, 7.6)
    ax.set_xlim(0, 16.4)
    ax.set_ylim(-0.7, 6.9)
    fig.text(0.02, 0.95, "Four public datasets, one pipeline, four questions", fontsize=18,
             fontweight="bold", color=TEXT, va="top")
    fig.text(0.02, 0.895, "Each layer is a separate schema; every script reruns from scratch and stops on failed checks",
             fontsize=11.5, color=TEXT_2, va="top")

    sources = [
        ("BTS on-time flights", ["CSV zips, 20 months", "11,730,351 flights"]),
        ("NOAA daily weather", ["JSON from the CDO API", "6 airport stations"]),
        ("NOAA Storm Events", ["CSV files from NCEI", "136,656 events"]),
        ("OurAirports", ["CSV", "86,350 airports"]),
    ]
    col_x = [0.3, 3.55, 6.8, 10.05, 13.3]
    w, h = 2.75, 1.25
    ax.text(col_x[0] + w / 2, 6.15, "Sources", ha="center", fontsize=11, color=TEXT_2)
    for i, (title, lines) in enumerate(sources):
        y = 4.85 - i * 1.45
        box(ax, col_x[0], y, w, h, title, lines, size=11.5)
        arrow(ax, col_x[0] + w, y + h / 2, col_x[1], 2.98 if i else 2.98)

    layers = [
        ("raw", ["As downloaded", "PostgreSQL; NOAA JSON", "in MongoDB Atlas"], MUTED, GRID),
        ("clean", ["Typed, deduplicated,", "one table per dataset", "Milestone 2"], MUTED, GRID),
        ("integrated", ["Linked by airport + day:", "airport bridge, daily rates,", "bad-weather + severe flags"], BLUE_LIGHT, BLUE),
        ("serving", ["Star schema:", "2 dimensions, 2 facts,", "usual-rate table"], BLUE_LIGHT, BLUE),
    ]
    for i, (title, lines, fill, edge) in enumerate(layers):
        x = col_x[i + 1]
        box(ax, x, 1.95, w, 2.05, title, lines, fill=fill, edge=edge,
            title_color=BLUE if edge == BLUE else TEXT, size=13)
        if i < 3:
            arrow(ax, x + w, 2.98, col_x[i + 2], 2.98)
        ax.text(x + w / 2, 6.15, ["Layer 1", "Layer 2", "Layer 3", "Layer 4"][i], ha="center",
                fontsize=11, color=TEXT_2)

    questions = ["Q1 Delay by cause", "Q2 Was it really bad weather?",
                 "Q3 Airlines in the same weather", "Q4 Recovery after severe weather"]
    ax.text(14.9, 5.6, "", ha="center")
    for i, q in enumerate(questions):
        ax.text(col_x[4] + w / 2, 1.55 - i * 0.36, q, ha="center", va="top", fontsize=10,
                color=TEXT)
    ax.text(col_x[4] + w / 2, 1.85, "analysis/ (SQL + Python charts)", ha="center", va="top",
            fontsize=9.5, color=TEXT_2, style="italic")
    arrow(ax, col_x[4] + w / 2, 1.95, col_x[4] + w / 2, 1.88)

    ax.text(0.3, -0.6, "PostgreSQL 16 in Docker on each laptop · MongoDB Atlas for the semi-structured NOAA JSON · "
            "Python (psycopg2, pandas, matplotlib) · code on GitHub",
            fontsize=10, color=TEXT_2)
    fig.savefig(HERE / "pipeline.png", facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


def star_schema():
    fig, ax = canvas(15, 8.2)
    fig.text(0.02, 0.96, "Serving layer: a small star schema", fontsize=18, fontweight="bold",
             color=TEXT, va="top")
    fig.text(0.02, 0.91, "Fact tables join to both dimensions by foreign key; Q4 also joins the usual-rate table",
             fontsize=11.5, color=TEXT_2, va="top")

    def table(x, y, w, name, grain, cols, highlight=False):
        h = 0.95 + 0.34 * len(cols)
        edge = BLUE if highlight else GRID
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    facecolor=BLUE_LIGHT if highlight else MUTED, edgecolor=edge,
                                    linewidth=1.3))
        ax.text(x + 0.2, y + h - 0.22, name, fontsize=12.5, fontweight="bold",
                color=BLUE if highlight else TEXT, va="top")
        ax.text(x + 0.2, y + h - 0.6, grain, fontsize=9.5, color=TEXT_2, va="top", style="italic")
        for i, c in enumerate(cols):
            ax.text(x + 0.2, y + h - 1.0 - i * 0.34, c, fontsize=10, color=TEXT, va="top",
                    family="monospace")
        return h

    table(0.3, 4.15, 4.0, "dim_airport", "361 airports", [
        "PK airport (IATA)", "airport_name, city, state", "latitude, longitude",
        "ghcnd_station, county_name,", "nws_zone_code", "study_airport, busiest_airport"])
    table(0.3, 0.55, 4.0, "dim_date", "608 days, Jan 2025 – Aug 2026", [
        "PK flight_date", "year, month, year_month", "day_of_week, is_weekend"])
    table(5.4, 3.0, 4.4, "fact_airport_day", "airport × day · 202,872 rows", [
        "PK airport, flight_date", "scheduled, cancelled, late flights", "delay_rate, cancellation_rate",
        "5 delay-cause minute columns", "bad_weather + triggers", "severe, storm_event_types"], True)
    table(5.4, 0.25, 4.4, "fact_airport_airline_day", "airport × airline × day · 816,338 rows", [
        "PK airport, airline, flight_date", "delay_rate, cancellation_rate",
        "weather_delay_min, bad_weather"], True)
    table(10.9, 4.0, 3.8, "airport_month_usual", "airport × month · 120 rows", [
        "PK airport, year_month", "usual_delay_rate", "usual_cancellation_rate",
        "(median, non-bad days)"])

    for (x1, y1, x2, y2) in [(4.3, 5.4, 5.4, 4.9), (4.3, 1.4, 5.4, 3.6), (4.3, 5.0, 5.4, 1.6),
                             (4.3, 1.1, 5.4, 1.0)]:
        arrow(ax, x2, y2, x1, y1)
    ax.add_patch(FancyArrowPatch((9.8, 4.9), (10.9, 5.2), arrowstyle="-", linestyle="--",
                                 color=TEXT_2, linewidth=1.2))
    ax.text(10.35, 4.2, "Q4 join on\nairport + month", fontsize=9, color=TEXT_2, ha="center")

    notes = ["Q1: fact_airport_day, all airports", "Q2: fact_airport_day, 6 study airports",
             "Q3: fact_airport_airline_day", "Q4: fact_airport_day + airport_month_usual"]
    for i, n in enumerate(notes):
        ax.text(10.9, 2.6 - i * 0.42, n, fontsize=10.5, color=TEXT)
    ax.text(10.9, 3.05, "Which question reads what", fontsize=11, fontweight="bold", color=TEXT)
    fig.savefig(HERE / "star_schema.png", facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    pipeline()
    star_schema()
