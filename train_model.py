"""
Train and evaluate the ticket price model.

Run from the project folder (with .venv active):
    python3 train_model.py

What it does:
  1. Loads every file in cleaned_w_venue_sizes/ into one table
     (sports + theater are still raw, so they get the same cleaning as create_dfs)
  2. Keeps US events, drops TBD / "if necessary" playoff games
  3. Target: tomorrow's % price change, y = log(price_tomorrow / price_today)
  4. Builds features (event info + recent price movement)
  5. Splits 80/20 by EVENT (no event in both train and test)
  6. Trains: baseline "no change", Linear Regression, Random Forest, Gradient Boosting
  7. Saves results/ (metrics, charts, trend table) and models/price_model.joblib
"""
import glob
import os

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupShuffleSplit

from transform import clean_id, feature_engineering

DATA_DIR = "cleaned_w_venue_sizes"
SEED = 42
os.makedirs("results", exist_ok=True)
os.makedirs("models", exist_ok=True)

KEEP = ["event_id", "promoter", "category", "event_date", "venue", "venue_size", "venue_type",
        "region_northeast", "region_south", "region_west", "country", "date_recorded",
        "lowest_price_usd", "days_before_event"]


# ---------------------------------------------------------------- 1. Load
def load_file(path):
    df = pd.read_csv(path, dtype={"event_id": str})
    if "promoter" not in df.columns:          # raw format (sports, theater): clean it like create_dfs
        # rename by name, not position (these files have venue_size instead of fees_included)
        df = df.rename(columns={"event": "promoter", "day": "date_recorded"})
        df["fees_included"] = None  # feature_engineering expects this column and drops it
        df = clean_id(df)
        df = feature_engineering(df)
        # keep the cheapest marketplace price per event per day (same result as lowest_price())
        df = (df.sort_values("lowest_price_usd")
                .drop_duplicates(["event_id", "date_recorded"])
                .sort_values(["event_id", "date_recorded"]))
    else:
        df["event_id"] = df["event_id"].astype(str).str.replace(r"^[a-z]+-", "", regex=True)
    return df[KEEP]


def load_all():
    files = sorted(glob.glob(f"{DATA_DIR}/*/*.csv"))
    df = pd.concat([load_file(f) for f in files], ignore_index=True)
    print(f"Loaded {len(files)} files: {len(df):,} rows, {df['event_id'].nunique():,} events")
    return df


# ---------------------------------------------------------------- 2. Filter
def filter_rows(df):
    n0 = len(df)
    df = df[df["country"] == "US"]
    tbd = df["promoter"].str.contains(r"\bTBD\b|If Necessary", case=False, na=False)
    df = df[~tbd]
    df = df[df["lowest_price_usd"] > 0]
    df = df.drop_duplicates(["event_id", "date_recorded"])
    print(f"Kept {len(df):,} of {n0:,} rows (US only, no TBD playoff games, price > 0)")
    return df.copy()


# ---------------------------------------------------------------- 3 + 4. Target and features
def build_features(df):
    df["event_date"] = pd.to_datetime(df["event_date"])
    df["date_recorded"] = pd.to_datetime(df["date_recorded"])
    df = df.sort_values(["event_id", "date_recorded"]).reset_index(drop=True)
    g = df.groupby("event_id")

    logp = np.log(df["lowest_price_usd"])
    df["log_price"] = logp
    gap_prev = g["date_recorded"].diff().dt.days
    gap_next = -g["date_recorded"].diff(-1).dt.days

    # Target: change to the NEXT day's price (only when the next day was actually recorded)
    df["y"] = np.where(gap_next == 1, g["log_price"].shift(-1) - logp, np.nan)

    # Recent movement (only uses today and earlier, so no peeking at the future)
    df["change_1d"] = np.where(gap_prev == 1, logp - g["log_price"].shift(1), 0.0)
    df["change_3d"] = (logp - g["log_price"].shift(3)).fillna(0.0)
    df["volatility_3d"] = g["change_1d"].transform(lambda s: s.rolling(3, min_periods=1).std()).fillna(0.0)
    df["vs_first_price"] = logp - g["log_price"].transform("first")
    df["vs_min_so_far"] = logp - g["log_price"].cummin()
    df["vs_max_so_far"] = logp - g["log_price"].cummax()
    df["days_tracked"] = g.cumcount() + 1

    # Event info
    df["log_venue_size"] = np.log1p(df["venue_size"])
    df["event_weekday"] = df["event_date"].dt.dayofweek
    df["weekend_event"] = df["event_weekday"].isin([4, 5, 6]).astype(int)
    df["event_month"] = df["event_date"].dt.month
    for r in ["region_northeast", "region_south", "region_west"]:
        df[r] = df[r].astype(str).str.lower().eq("true").astype(int)

    # Category and venue type as 0/1 columns (one-hot). Works for every model type;
    # a single 1-4 code would make linear regression treat Theater as "4x Comedy".
    df = pd.get_dummies(df, columns=["category", "venue_type"], prefix=["cat", "vt"], dtype=int)
    return df


def feature_columns(df):
    base = ["days_before_event", "log_price", "change_1d", "change_3d", "volatility_3d",
            "vs_first_price", "vs_min_so_far", "vs_max_so_far", "days_tracked",
            "log_venue_size", "event_weekday", "weekend_event", "event_month",
            "region_northeast", "region_south", "region_west"]
    return base + [c for c in df.columns if c.startswith(("cat_", "vt_"))]


# ---------------------------------------------------------------- 5-7. Train and evaluate
def evaluate(name, y_true, y_pred, price_today, rows):
    price_true = price_today * np.exp(y_true)
    price_pred = price_today * np.exp(y_pred)
    moved = y_true != 0
    direction = (np.sign(y_pred[moved]) == np.sign(y_true[moved])).mean() if moved.any() else np.nan
    return {"model": name, "rows": rows,
            "MAE ($)": mean_absolute_error(price_true, price_pred),
            "MAE (% change)": mean_absolute_error(y_true, y_pred) * 100,
            "RMSE (% change)": np.sqrt(np.mean((y_true - y_pred) ** 2)) * 100,
            "R2": r2_score(y_true, y_pred),
            "direction right (when price moved)": direction}


def main():
    df = build_features(filter_rows(load_all()))
    data = df.dropna(subset=["y"]).copy()
    feats = feature_columns(data)
    nan = data[feats].isna().sum()
    if nan.any():
        print("Filling missing values with the median:", nan[nan > 0].to_dict())
        data[feats] = data[feats].fillna(data[feats].median())
    print(f"Modeling table: {len(data):,} rows, {data['event_id'].nunique():,} events, {len(feats)} features")

    split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
    tr, te = next(split.split(data, groups=data["event_id"]))
    train, test = data.iloc[tr], data.iloc[te]
    X_tr, y_tr, X_te, y_te = train[feats], train["y"], test[feats], test["y"].to_numpy()
    print(f"Days where the price did not change: {(data['y'] == 0).mean():.0%}")
    print(f"Train {len(train):,} rows / test {len(test):,} rows (split by event)")

    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=150, max_depth=14, min_samples_leaf=40,
                                               n_jobs=-1, random_state=SEED),
        "Gradient Boosting": HistGradientBoostingRegressor(max_iter=400, learning_rate=0.05,
                                                           min_samples_leaf=60, random_state=SEED),
    }
    preds = {"Baseline (no change)": np.zeros(len(test))}
    for name, m in models.items():
        print(f"Training {name}...")
        m.fit(X_tr, y_tr)
        preds[name] = m.predict(X_te)

    # Overall metrics
    price_today = test["lowest_price_usd"].to_numpy()
    rows = [evaluate(n, y_te, p, price_today, len(test)) for n, p in preds.items()]
    metrics = pd.DataFrame(rows)
    base_mae = metrics.loc[0, "MAE (% change)"]
    metrics["MASE (vs no change)"] = metrics["MAE (% change)"] / base_mae
    metrics.round(4).to_csv("results/metrics.csv", index=False)
    print("\n=== Test results ===")
    print(metrics.round(3).to_string(index=False))

    # Best = lowest RMSE. (MAE favours "no change", because the price stays the same on 56% of days;
    # RMSE rewards catching the big moves, which is what matters for buy/wait.)
    best = metrics.iloc[1:].sort_values("RMSE (% change)").iloc[0]["model"]
    print(f"\nBest model: {best}")

    # Per category
    cat = test[[c for c in feats if c.startswith("cat_")]].idxmax(axis=1).str.replace("cat_", "")
    per_cat = []
    for c in sorted(cat.unique()):
        mask = (cat == c).to_numpy()
        for n in ["Baseline (no change)", best]:
            r = evaluate(n, y_te[mask], preds[n][mask], price_today[mask], int(mask.sum()))
            r["category"] = c
            per_cat.append(r)
    per_cat = pd.DataFrame(per_cat)
    per_cat.round(4).to_csv("results/metrics_by_category.csv", index=False)
    print("\n=== By category ===")
    print(per_cat[["category", "model", "rows", "MAE ($)", "RMSE (% change)", "R2", "direction right (when price moved)"]].round(3).to_string(index=False))

    # Feature importance (Random Forest's built-in measure)
    rf = models["Random Forest"]
    imp = pd.Series(rf.feature_importances_, index=feats).sort_values(ascending=False)
    imp.round(4).to_csv("results/feature_importance.csv", header=["importance"])
    top = imp.head(12)[::-1]
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.barh(top.index, top.values, color="#257de0", height=0.6)
    ax.set_title("What drives tomorrow's price change (Random Forest)", fontsize=11, loc="left", color="#191919")
    ax.set_xlabel("Importance", color="#666666")
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    ax.tick_params(colors="#666666")
    fig.tight_layout()
    fig.savefig("results/feature_importance.png", dpi=150)
    plt.close(fig)

    # Example events: predicted vs actual next-day price
    best_model = models[best]
    ex_ids = (test.groupby("event_id").size().sort_values(ascending=False).index[:3])
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    for ax, eid in zip(axes, ex_ids):
        e = test[test["event_id"] == eid].sort_values("days_before_event", ascending=False)
        actual = e["lowest_price_usd"] * np.exp(e["y"])
        pred = e["lowest_price_usd"] * np.exp(best_model.predict(e[feats]))
        x = e["days_before_event"] - 1
        ax.plot(x, actual, color="#257de0", lw=2, label="Actual")
        ax.plot(x, pred, color="#f47230", lw=2, ls="--", label=f"Predicted ({best})")
        ax.invert_xaxis()
        ax.set_title(str(e["promoter"].iloc[0])[:45], fontsize=9, loc="left", color="#191919")
        ax.set_xlabel("Days before event", color="#666666")
        ax.set_ylabel("Price ($)", color="#666666")
        for s in ["top", "right"]:
            ax.spines[s].set_visible(False)
    axes[0].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig("results/example_events.png", dpi=150)
    plt.close(fig)

    # Trend table for the app: typical % change by category and days before event
    cat_all = data[[c for c in feats if c.startswith("cat_")]].idxmax(axis=1).str.replace("cat_", "")
    trend = (data.assign(category=cat_all, change_pct=(np.exp(data["y"]) - 1) * 100)
                 .query("days_before_event <= 60")
                 .groupby(["category", "days_before_event"])["change_pct"]
                 .agg(mean_change_pct="mean", median_change_pct="median",
                      pct_of_days_price_dropped=lambda s: (s < 0).mean() * 100, n="size")
                 .reset_index())
    trend.round(3).to_csv("results/trend_table.csv", index=False)

    joblib.dump({"model": best_model, "features": feats, "name": best}, "models/price_model.joblib")
    print("\nSaved: results/metrics.csv, metrics_by_category.csv, feature_importance.png/.csv, "
          "example_events.png, trend_table.csv, models/price_model.joblib")


if __name__ == "__main__":
    main()
