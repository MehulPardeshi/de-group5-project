"""Q4: after a severe-weather day, how many days do ORD, DEN, ATL and DFW take to get back to normal?

Reads the two serving-table exports (CSV), builds recovery episodes for four scenarios,
and writes a summary table, an episode table and one chart next to this script.

    python make_charts.py                      # data in <repo>/data
    python make_charts.py --data-dir /path/to/csvs

Definitions (issue #76 / #105):
  usual     = median delay rate on non-bad-weather days, same airport, same year and month
              (taken from airport_month_usual.csv)
  recovered = the first 2 days in a row within THRESHOLD points of usual
              (5 points = main, 1 point = sensitivity check)
Scenarios:
  main_5pt / main_1pt : Drought, Heat and Excessive Heat do not count as severe weather
  all_5pt  / all_1pt  : every storm event type counts (comparison)

Missing storm data: Storm Events is loaded through Aug 31, 2026. A recovery that has not
happened by the last day in the data is labelled "not recovered yet" (never dropped, and
never given a made-up recovery time).

If a column name below does not match your CSV, edit the CANDIDATES dictionaries.
"""
import argparse
import re
import sys
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
FACT_FILE = "fact_airport_day_study_airports.csv"
USUAL_FILE = "airport_month_usual.csv"
MINOR_TYPES = {"drought", "heat", "excessive heat"}
SCENARIOS = {  # name: (exclude minor types?, threshold as a fraction)
    "main_5pt": (True, 0.05),
    "main_1pt": (True, 0.01),
    "all_5pt": (False, 0.05),
    "all_1pt": (False, 0.01),
}
STUDY_AIRPORTS = ["ORD", "DEN", "ATL", "DFW"]

FACT_CANDIDATES = {
    "airport": ["airport", "airport_code", "iata", "origin"],
    "date": ["flight_date", "date", "fl_date", "day"],
    "rate": ["delay_rate", "delayed_share", "share_delayed", "pct_delayed", "delay_pct"],
    "severe": ["severe", "severe_weather_flag", "severe_flag", "is_severe", "severe_weather", "severe_day"],
    "types": ["storm_event_types"],
}
USUAL_CANDIDATES = {
    "airport": ["airport", "airport_code", "iata", "origin"],
    "year_month": ["year_month"],
    "year": ["year"],
    "month": ["month"],
    "usual": ["usual_delay_rate", "usual_rate", "usual", "median_delay_rate"],
}


def pick(df, names, label, required=True):
    lower = {c.lower(): c for c in df.columns}
    for n in names:
        if n in lower:
            return lower[n]
    if required:
        sys.exit(f"Could not find a '{label}' column. Columns in the file: {list(df.columns)}\n"
                 f"Add the right name to the CANDIDATES dictionaries at the top of this script.")
    return None


def to_bool(s):
    return s.astype(str).str.strip().str.lower().isin(["true", "t", "1", "1.0", "yes", "y"])


def to_fraction(s):
    s = pd.to_numeric(s, errors="coerce")
    return s / 100 if s.max() > 1.5 else s  # percentages -> fractions


def has_major_type(text):
    """True if at least one event type is NOT Drought / Heat / Excessive Heat."""
    if pd.isna(text) or not str(text).strip():
        return False
    # handles Postgres arrays such as {Hail,"Excessive Heat"} as well as "a; b"
    cleaned = str(text).strip().strip("{}").replace('"', "")
    parts = [p.strip().lower() for p in re.split(r"[,;|]", cleaned) if p.strip()]
    return any(p not in MINOR_TYPES for p in parts)


def load(data_dir):
    fact = pd.read_csv(data_dir / FACT_FILE)
    usual = pd.read_csv(data_dir / USUAL_FILE)

    fc = {k: pick(fact, v, k, required=(k != "severe" and k != "types")) for k, v in FACT_CANDIDATES.items()}
    uc = {k: pick(usual, v, k, required=(k in ("airport", "usual"))) for k, v in USUAL_CANDIDATES.items()}
    if uc["year_month"]:  # e.g. "2025-01"
        ym = pd.to_datetime(usual[uc["year_month"]].astype(str).str.strip() + "-01")
        usual["_year"], usual["_month"] = ym.dt.year, ym.dt.month
        uc["year"], uc["month"] = "_year", "_month"
    elif not (uc["year"] and uc["month"]):
        sys.exit(f"airport_month_usual needs year_month or year + month columns: {list(usual.columns)}")

    f = pd.DataFrame({
        "airport": fact[fc["airport"]].astype(str).str.strip().str.upper(),
        "date": pd.to_datetime(fact[fc["date"]]).dt.normalize(),
        "rate": to_fraction(fact[fc["rate"]]),
    })
    f["types"] = fact[fc["types"]] if fc["types"] else ""
    if fc["severe"]:
        f["severe_all"] = to_bool(fact[fc["severe"]])  # f/t, true/false, 1/0
    else:  # no flag column: any storm event on the day counts
        f["severe_all"] = f["types"].fillna("").astype(str).str.strip().ne("")
    f["severe_main"] = f["severe_all"] & f["types"].map(has_major_type)
    if not fc["types"]:
        print("WARNING: no storm_event_types column; main and all-event versions will be identical.")
        f["severe_main"] = f["severe_all"]

    u = pd.DataFrame({
        "airport": usual[uc["airport"]].astype(str).str.strip().str.upper(),
        "year": pd.to_numeric(usual[uc["year"]]),
        "month": pd.to_numeric(usual[uc["month"]]),
        "usual": to_fraction(usual[uc["usual"]]),
    })
    f = f[f["airport"].isin(STUDY_AIRPORTS)].copy()
    f["year"], f["month"] = f["date"].dt.year, f["date"].dt.month
    f = f.merge(u, on=["airport", "year", "month"], how="left")
    f["gap"] = f["rate"] - f["usual"]
    return f.drop_duplicates(["airport", "date"])


def episodes_for(f, severe_col, thr, data_end):
    out = []
    for airport, g in f.groupby("airport"):
        g = g.set_index("date").sort_index()
        g = g.reindex(pd.date_range(g.index.min(), data_end))  # full daily spine
        sev = g[severe_col].fillna(False).astype(bool)
        ok = g["gap"].abs().le(thr + 1e-12) & g["gap"].notna()
        # a "good" day starts 2 normal, non-severe days in a row
        good = ok & ~sev & ok.shift(-1, fill_value=False) & ~sev.shift(-1, fill_value=True)
        good_dates = g.index.to_series().where(good)
        next_good = good_dates.shift(-1).bfill()  # first good start strictly after each day
        sv = pd.DataFrame({"date": g.index, "next_good": next_good.values})[sev.values]
        if sv.empty:
            continue
        # severe days that share the same recovery date are one episode (a new storm before
        # recovery extends the episode instead of starting a new one)
        for nxt, last in sv.groupby("next_good", dropna=False)["date"].max().items():
            recovered = pd.notna(nxt)
            out.append({
                "airport": airport,
                "last_severe_day": last.date(),
                "recovered": recovered,
                "days_to_recover": (nxt - last).days if recovered else np.nan,
                "days_observed": (data_end - last).days,
            })
    return pd.DataFrame(out)


def summarize(ep):
    rows = []
    for airport, g in ep.groupby("airport"):
        rec = g[g["recovered"]]
        lower = np.where(g["recovered"], g["days_to_recover"], g["days_observed"])
        eligible = g[g["recovered"] | (g["days_observed"] >= 3)]
        rows.append({
            "airport": airport,
            "episodes": len(g),
            "recovered": len(rec),
            "not_recovered_yet": int((~g["recovered"]).sum()),
            "median_days": rec["days_to_recover"].median(),
            "mean_days": rec["days_to_recover"].mean(),
            "median_days_lower_bound": float(np.median(lower)),
            "share_recovered_within_3d": ((eligible["recovered"] & (eligible["days_to_recover"] <= 3)).mean()
                                          if len(eligible) else np.nan),
        })
    return pd.DataFrame(rows)


def make_chart(summary, path):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
    width = 0.38
    x = np.arange(len(STUDY_AIRPORTS))
    for ax, pt in zip(axes, ["5pt", "1pt"]):
        for i, (kind, label) in enumerate([("main", "Main (no Drought / Heat)"), ("all", "All event types")]):
            s = summary[summary["scenario"] == f"{kind}_{pt}"].set_index("airport").reindex(STUDY_AIRPORTS)
            vals = s["median_days"].fillna(0).values
            bars = ax.bar(x + (i - 0.5) * width, vals, width, label=label)
            for b, (_, r) in zip(bars, s.iterrows()):
                if pd.notna(r["episodes"]):
                    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.05,
                            f"n={int(r['episodes'])}\n{int(r['not_recovered_yet'])} open",
                            ha="center", va="bottom", fontsize=7)
        ax.set_ylim(0, summary["median_days"].max() * 1.22)  # headroom so the labels clear the panel title
        ax.set_xticks(x)
        ax.set_xticklabels(STUDY_AIRPORTS)
        ax.set_title(f"Within {pt[0]} point{'s' if pt[0] != '1' else ''} of usual, 2 days in a row")
        ax.set_xlabel("Airport")
    axes[0].set_ylabel("Median days to recover (recovered episodes)")
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("Q4: days to get back to normal after severe weather", y=1.0)
    fig.text(0.5, -0.02, "n = severe-weather episodes; 'open' = not recovered yet on the last day of data (excluded from the median)",
             ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=str(HERE.parents[1] / "data"))
    args = ap.parse_args()
    data_dir = Path(args.data_dir)

    f = load(data_dir)
    data_end = f["date"].max()
    print(f"Data: {f['date'].min().date()} to {data_end.date()}, airports {sorted(f['airport'].unique())}")
    missing_usual = f["usual"].isna().sum()
    if missing_usual:
        print(f"NOTE: {missing_usual} airport-days have no usual rate; they cannot count as 'normal'.")

    all_ep, all_sum = [], []
    for name, (exclude_minor, thr) in SCENARIOS.items():
        col = "severe_main" if exclude_minor else "severe_all"
        ep = episodes_for(f, col, thr, data_end)
        ep.insert(0, "scenario", name)
        all_ep.append(ep)
        s = summarize(ep)
        s.insert(0, "scenario", name)
        all_sum.append(s)
    episodes = pd.concat(all_ep, ignore_index=True)
    summary = pd.concat(all_sum, ignore_index=True)

    # Result tables go next to the input CSVs (data/ is git-ignored); only the chart is committed.
    episodes.to_csv(data_dir / "q4_episodes.csv", index=False)
    summary.round(2).to_csv(data_dir / "q4_summary.csv", index=False)
    make_chart(summary, HERE / "q4_recovery.png")

    pd.set_option("display.width", 200)
    print(summary.round(2).to_string(index=False))
    print(f"\nWrote q4_summary.csv and q4_episodes.csv in {data_dir}, and q4_recovery.png in {HERE}")


if __name__ == "__main__":
    main()
