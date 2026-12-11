"""
Run every cleaning check on Navya's files (Sports + Theater) in one go.

How to run (from the project folder, with .venv active):
    python3 check_all.py                 # all 10 files
    python3 check_all.py Theater/theater-2026-08.csv   # just one file

What it does for each file:
  1. Loads it with Rachel's create_dfs() (same cleaning steps as by hand)
  2. Runs all the checks from notes.md and prints a short summary
  3. Saves the cleaned table to cleaned/<file name>.csv
  4. Writes everything to cleaning_report.md so we can paste it into the log / spreadsheet

Venue sizes are looked up once and saved in venue_sizes.csv, so re-running never repeats a search.
"""
import os
import sys

import pandas as pd

from transform import create_dfs

FILES = [f"Theater/theater-2026-{m}.csv" for m in ("07", "08", "09", "10", "11")] + \
        [f"Sports/sports-2026-{m}.csv" for m in ("07", "08", "09", "10", "11")]

EXPECTED_TYPES = {
    "event_date": "datetime", "date_recorded": "datetime",
    "lowest_price_usd": "float|int", "days_before_event": "int", "event_month": "int",
    "region_northeast": "bool", "region_south": "bool", "region_west": "bool",
}


def check_file(path):
    flags = []   # things worth a closer look
    lines = []   # summary lines

    original_df, all_prices, best_prices, df = create_dfs(path)
    df = df.reset_index(drop=True)

    n_events = df["event_id"].nunique()
    lines.append(f"Rows: {len(original_df):,} raw -> {len(df):,} after keeping cheapest price per day | Events: {n_events:,}")

    # --- IDs -------------------------------------------------------------
    bad_ids = df["event_id"][~df["event_id"].str.fullmatch(r"\d+")]
    if len(bad_ids):
        flags.append(f"{bad_ids.nunique()} event_ids are not plain numbers, e.g. {bad_ids.iloc[0]}")
    per_id = df.groupby("event_id").agg(dates=("event_date", "nunique"), venues=("venue", "nunique"))
    shared = per_id[(per_id["dates"] > 1) | (per_id["venues"] > 1)]
    if len(shared):
        flags.append(f"{len(shared)} event_ids cover more than one date or venue (IDs not unique per event)")

    # --- Duplicates ------------------------------------------------------
    full_dups = original_df.duplicated().sum()
    day_dups = df.duplicated(subset=["event_id", "date_recorded"]).sum()
    lines.append(f"Duplicates: {full_dups} full-row in raw file, {day_dups} event+day in cleaned")
    if full_dups:
        flags.append(f"{full_dups} exact duplicate rows in the raw file (collapsed by lowest_price)")
    if day_dups:
        flags.append(f"{day_dups} events have two prices on the same day after cleaning")

    # --- Missing values --------------------------------------------------
    missing = df.isna().sum()
    missing = missing[missing > 0]
    if len(missing):
        lines.append("Missing: " + ", ".join(f"{c} {n:,} ({n / len(df):.0%})" for c, n in missing.items()))
    else:
        lines.append("Missing: none")
    us = df["country"].isin(["US", "USA", "United States"])
    us_no_state = (us & df["state"].isna()).sum()
    if us_no_state:
        cities = df.loc[us & df["state"].isna(), "city"].value_counts().head(5)
        flags.append(f"{us_no_state:,} US rows have no state (city not found). Top cities: {dict(cities)}")

    # --- Prices / outliers -----------------------------------------------
    p = df["lowest_price_usd"]
    zero = (p <= 0).sum()
    if zero:
        flags.append(f"{zero} rows with price <= $0")
    top = df.loc[p.idxmax()]
    lines.append(f"Prices: min ${p.min():,}, median ${p.median():,.0f}, max ${p.max():,} "
                 f"({top['promoter']}, {top['days_before_event']} days out)")
    if p.max() >= 5000:
        flags.append(f"Very high max price ${p.max():,} ({top['promoter']}), check it is real")
    ev_median = df.groupby("event_id")["lowest_price_usd"].transform("median")
    spikes = df[p > 5 * ev_median]
    if len(spikes):
        flags.append(f"{len(spikes)} rows are >5x their event's median price (spikes, maybe valid), "
                     f"across {spikes['event_id'].nunique()} events")

    # --- Dates ------------------------------------------------------------
    calc = (pd.to_datetime(df["event_date"]) - pd.to_datetime(df["date_recorded"])).dt.days
    mismatch = (calc != df["days_before_event"]).sum()
    after = (df["days_before_event"] < 0).sum()
    lines.append(f"days_before_event: {mismatch} mismatches, {after} recorded after the event")
    if mismatch:
        flags.append(f"{mismatch} rows where days_before_event != event_date - date_recorded")
    if after:
        flags.append(f"{after} rows recorded after the event happened")
    gaps = df.groupby("event_id")["days_before_event"].agg(lambda d: d.max() - d.min() + 1 - d.nunique())
    if (gaps > 0).any():
        flags.append(f"{(gaps > 0).sum()} events have missing days in their price history")
    short = df.groupby("event_id").size()
    lines.append(f"Days tracked per event: median {short.median():.0f}, {(short < 5).sum()} events with < 5 days")

    # --- Data types -------------------------------------------------------
    wrong = []
    for col, kind in EXPECTED_TYPES.items():
        dt = str(df[col].dtype).lower()
        if not any(k in dt for k in kind.split("|")):
            wrong.append(f"{col} is {df[col].dtype} (expected {kind})")
    if wrong:
        flags.append("Wrong data types: " + "; ".join(wrong))

    # --- Categories -------------------------------------------------------
    for col in ["category", "country", "marketplace"]:
        lines.append(f"{col}: {dict(df[col].value_counts())}")
    expected_cat = path.split("/")[0].rstrip("s") if "Sports" not in path else "Sports"
    if set(df["category"].unique()) != {expected_cat}:
        flags.append(f"category has unexpected values: {list(df['category'].unique())}")
    if "Canada" in set(df["country"]):
        flags.append("country mixes 'CA' and 'Canada'")
    tbd = df[df["promoter"].str.contains(r"\bTBD\b|If Necessary", case=False, na=False)]["event_id"].nunique()
    if tbd:
        flags.append(f"{tbd} events are TBD / 'if necessary' playoff games (may never be played; consider excluding)")
    non_us = (~us).sum()
    if non_us:
        flags.append(f"{non_us:,} rows ({non_us / len(df):.0%}) are outside the US (no state/region)")
    lines.append(f"Venues: {df['venue'].nunique():,} | venue_size found for "
                 f"{df.drop_duplicates('venue')['venue_size'].notna().mean():.0%} of venues, "
                 f"{df['venue_size'].notna().mean():.0%} of rows")

    vt = df.drop_duplicates("event_id")["venue_type"].value_counts(normalize=True)
    lines.append("venue_type (share of events): " + ", ".join(f"{k} {v:.0%}" for k, v in vt.items()))
    if vt.get("other", 0) > 0.15:
        flags.append(f"{vt['other']:.0%} of events have venue_type 'other' (name gives no clue)")

    # --- Save cleaned table -----------------------------------------------
    os.makedirs("cleaned", exist_ok=True)
    out = os.path.join("cleaned", os.path.basename(path))
    df.to_csv(out, index=False)
    lines.append(f"Saved cleaned table to {out}")

    return lines, flags


def main():
    files = sys.argv[1:] or FILES
    report = ["# Cleaning report (Navya: Sports + Theater)\n"]
    for path in files:
        print(f"\n=== {path} ===")
        try:
            lines, flags = check_file(path)
        except Exception as e:
            print(f"  FAILED: {type(e).__name__}: {e}")
            report.append(f"## {path}\nFAILED: {type(e).__name__}: {e}\n")
            continue
        for l in lines:
            print("  " + l)
        print("  FLAGS:" if flags else "  FLAGS: none")
        for f in flags:
            print("   - " + f)
        report.append(f"## {path}\n" + "\n".join(f"- {l}" for l in lines) +
                      "\n\n**Flags**\n" + ("\n".join(f"- {f}" for f in flags) if flags else "- none") + "\n")
    with open("cleaning_report.md", "w") as fh:
        fh.write("\n".join(report))
    print("\nFull report written to cleaning_report.md")


if __name__ == "__main__":
    main()
