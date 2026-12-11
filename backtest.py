"""
Backtest: would following the model's buy/wait advice have saved money?

Run after train_model.py (it uses models/price_model.joblib):
    python3 backtest.py

The story it simulates, for every test event (events the model never trained on):
  - A buyer starts looking about 30 days before the event.
  - Each day the model predicts tomorrow's price change.
      * If it predicts a drop bigger than THRESHOLD -> WAIT one more day
      * Otherwise -> BUY today
  - If the model keeps saying wait, the buyer buys on the last day we have data.

Compared with two simple strategies:
  - Buy now:        buy on the first day (about 30 days out)
  - Buy last minute: buy on the last day before the event
and with the best possible price (perfect hindsight) as a reference.

The threshold is picked on the TRAINING events, then tested on the test events,
so the result isn't tuned to the answer.
"""
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

from train_model import SEED, build_features, filter_rows, load_all

START_WINDOW = (25, 30)   # buyer starts looking between 25 and 30 days before the event
END_MAX = 3               # event must have a price recorded 3 or fewer days before it
THRESHOLDS = [0, 1, 2, 3, 5, 8, 12]   # % predicted drop needed to say "wait"


def scenarios(df):
    """One buying window per event: from its first day in START_WINDOW to its last recorded day."""
    out = []
    for eid, e in df.groupby("event_id", sort=False):
        e = e.sort_values("days_before_event", ascending=False)
        start = e[e["days_before_event"].between(*START_WINDOW)]
        if start.empty or e["days_before_event"].min() > END_MAX:
            continue
        window = e[e["days_before_event"] <= start["days_before_event"].iloc[0]]
        if len(window) >= 3:
            out.append(window)
    return out


def simulate(window, pred, threshold):
    """Walk through the days; buy on the first day the model doesn't predict a big enough drop."""
    prices = window["lowest_price_usd"].to_numpy()
    drop = (np.exp(pred) - 1) * 100            # predicted % change tomorrow
    for i in range(len(prices) - 1):
        if drop[i] > -threshold:               # not a big enough predicted drop -> buy now
            return prices[i], i
    return prices[-1], len(prices) - 1         # never bought -> buy on the last day


def run(windows, model, feats, threshold):
    rows = []
    for w in windows:
        pred = model.predict(w[feats])
        paid, day_idx = simulate(w, pred, threshold)
        p = w["lowest_price_usd"].to_numpy()
        rows.append({"event_id": w["event_id"].iloc[0],
                     "category": w["category_name"].iloc[0],
                     "buy_now": p[0], "buy_last_minute": p[-1], "model": paid,
                     "best_possible": p.min(), "days_waited": day_idx})
    return pd.DataFrame(rows)


def main():
    saved = joblib.load("models/price_model.joblib")
    model, feats = saved["model"], saved["features"]

    df = build_features(filter_rows(load_all()))
    df["category_name"] = df[[c for c in df.columns if c.startswith("cat_")]].idxmax(axis=1).str.replace("cat_", "")
    df[feats] = df[feats].fillna(df[feats].median())

    # Same event split as train_model.py (same seed, same events with a target)
    has_y = df.dropna(subset=["y"])
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED)
                  .split(has_y, groups=has_y["event_id"]))
    train_ids, test_ids = set(has_y.iloc[tr]["event_id"]), set(has_y.iloc[te]["event_id"])

    train_w = scenarios(df[df["event_id"].isin(train_ids)])
    test_w = scenarios(df[df["event_id"].isin(test_ids)])
    print(f"Buying scenarios: {len(train_w):,} training events, {len(test_w):,} test events")

    # 1. Pick the threshold on training events
    print("\nChoosing the 'wait' threshold on training events:")
    best_t, best_saving = None, -np.inf
    for t in THRESHOLDS:
        r = run(train_w, model, feats, t)
        saving = (r["buy_now"] - r["model"]).mean()
        print(f"  wait if predicted drop > {t:>2}%: avg saving vs buy now ${saving:6.2f}")
        if saving > best_saving:
            best_t, best_saving = t, saving
    print(f"Chosen threshold: {best_t}%")

    # 2. Test it on events the model never saw
    res = run(test_w, model, feats, best_t)
    res.to_csv("results/backtest_events.csv", index=False)

    strategies = ["buy_now", "buy_last_minute", "model", "best_possible"]
    summary = pd.DataFrame({
        "avg price paid ($)": res[strategies].mean(),
        "avg saving vs buy now ($)": res["buy_now"].mean() - res[strategies].mean(),
        "saving vs buy now (%)": (1 - res[strategies].sum() / res["buy_now"].sum()) * 100,
    }).rename(index={"buy_now": "Buy now (~30 days out)", "buy_last_minute": "Buy last minute",
                     "model": "Follow our model", "best_possible": "Best possible (hindsight)"})
    summary.round(2).to_csv("results/backtest_summary.csv")

    beat = (res["model"] < res["buy_now"]).mean() * 100
    worse = (res["model"] > res["buy_now"]).mean() * 100
    print(f"\n=== Test events ({len(res):,}) ===")
    print(summary.round(2).to_string())
    print(f"\nFollowing the model: cheaper than buying now for {beat:.0f}% of events, "
          f"more expensive for {worse:.0f}%, same for {100 - beat - worse:.0f}%")
    print(f"Average days waited: {res['days_waited'].mean():.1f}")

    by_cat = res.groupby("category").apply(
        lambda g: pd.Series({"events": len(g),
                             "saving vs buy now ($)": (g["buy_now"] - g["model"]).mean(),
                             "last minute vs buy now ($)": (g["buy_now"] - g["buy_last_minute"]).mean()}),
        include_groups=False)
    by_cat.round(2).to_csv("results/backtest_by_category.csv")
    print("\nBy category:")
    print(by_cat.round(2).to_string())

    # Chart: average price paid per strategy
    labels = ["Buy now", "Buy last minute", "Follow our model", "Best possible"]
    vals = summary["avg price paid ($)"].to_numpy()
    colors = ["#9c9c9c", "#9c9c9c", "#257de0", "#cce3fd"]
    fig, ax = plt.subplots(figsize=(7, 3.8))
    bars = ax.bar(labels, vals, color=colors, width=0.6)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v, f"${v:,.0f}", ha="center", va="bottom",
                fontsize=10, color="#191919")
    ax.set_title(f"Average price paid per ticket ({len(res):,} test events)", loc="left",
                 fontsize=11, color="#191919")
    ax.set_ylabel("Price ($)", color="#666666")
    ax.tick_params(colors="#666666")
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig("results/backtest.png", dpi=150)
    plt.close(fig)
    print("\nSaved: results/backtest_summary.csv, backtest_by_category.csv, backtest_events.csv, backtest.png")


if __name__ == "__main__":
    main()
