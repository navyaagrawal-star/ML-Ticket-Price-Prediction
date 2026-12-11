# Ticket Price Prediction: Buy Now or Wait?

A machine learning project that predicts how secondary-market ticket prices move in the days before an event, and turns that prediction into a simple recommendation: **buy now, or wait**.

Built by Rachel and Navya Agrawal.

---

## The question

You're looking at a ticket today. Will it be cheaper tomorrow, or should you buy it now?

We frame this as a prediction task. For every event and every day, the model looks at what is known today (the event, the venue, how the price has been moving) and predicts the **percentage change in price tomorrow**. Percent change is used instead of dollars so that a $40 comedy ticket and a $400 concert ticket can be compared on equal terms.

---

## Data

- **Source:** daily lowest resale prices from the TixInfo price index, collected across several marketplaces (Ticket Squeeze, HelloTickets, TicketNetwork)
- **Period:** July to November 2026
- **Categories:** Music, Sports, Theater, Comedy
- **Size after cleaning:** about 335,000 daily prices from roughly 23,000 events

### Cleaning

Done in `transform.py`, `cleaning.py` and `check_all.py`:

- Kept the cheapest price per event per day across marketplaces
- Removed source prefixes from event IDs (`sg-`, `tn-`, `ht-`, `tm-`)
- Fixed state lookups for cities that share a name with smaller towns (for example, Las Vegas was being matched to New Mexico)
- Added region columns (Northeast, South, West, with Midwest as the reference)
- Added venue size and a `venue_type` column from the venue name (stadium, arena, theater, club, amphitheater, music venue, casino/hotel)
- Converted dates to proper date types and standardized country codes

`check_all.py` runs every data quality check on a set of files and writes a summary to `cleaning_report.md`.

### Filters applied before modeling

- US events only (region features are US-specific)
- Removed TBD and "if necessary" playoff games, which may never be played and have unreliable prices
- Removed prices of $0 or less

---

## Features

**About the event**
- Category, venue type, venue size
- Days before the event
- Region, event weekday, weekend flag, month

**About recent price behavior**
- Change since yesterday and over the last three days
- Recent volatility
- Today's price compared with the event's first, lowest and highest price so far
- Number of days the event has been tracked

Every feature uses only information available on that day, so the model never sees the future.

---

## Model

`train_model.py` trains and compares four approaches:

| Model | Idea |
|---|---|
| Baseline | Always predict "no change" |
| Linear Regression | One weighted sum of the features |
| Random Forest | Many decision trees averaged together |
| Gradient Boosting | Decision trees built in sequence, each correcting the errors of the previous ones |

**Evaluation:** 20% of events are held out and never seen during training. The split is by event, not by day, so the model can't learn one date of a show and be tested on another date of the same show.

### Results (61,997 test rows)

| Model | RMSE (% change) | R² | Direction correct when price moved |
|---|---|---|---|
| Baseline (no change) | 16.1 | 0.00 | n/a |
| Linear Regression | 15.4 | 0.08 | 58% |
| Random Forest | 14.2 | 0.22 | 61% |
| **Gradient Boosting** | **14.0** | **0.23** | **62%** |

Ticket prices are very stable: on more than half of all days the price doesn't change, which makes "no change" a strong baseline. Gradient Boosting explains about 23% of daily price movement, reduces large errors by about 12%, and predicts the direction correctly 62% of the time (50% would be chance).

By category, R² is highest for Music (0.28) and Sports (0.22), followed by Theater (0.17) and Comedy (0.06).

**Most important features:** today's price and yesterday's change (prices tend to fall back after a spike), followed by volatility and days remaining.

---

## Backtest: does following the model save money?

`backtest.py` simulates a buyer on 817 test events. The buyer starts looking about 30 days before each event. Each day the model predicts tomorrow's change: if it predicts a drop, the buyer waits; otherwise, they buy. The waiting rule is chosen on training events only.

| Strategy | Avg price paid | Saving vs. buying now |
|---|---|---|
| Buy now (~30 days out) | $105.44 | none |
| Buy last minute | $89.37 | 15.2% |
| **Follow our model** | **$88.61** | **16.0%** |
| Best possible (hindsight) | $67.04 | 36.4% |

Following the model saves about 16% compared with buying a month ahead. Waiting until the last minute saves almost as much on paper, but sold-out events don't appear in the data, so always waiting looks safer than it really is. The model captures the savings without waiting until the very end. It does best for Sports ($20.11 saved per ticket vs. $13.26 for last-minute buying) and Theater ($12.13 vs. $8.66).

---

## Repository structure

```
cleaned_w_venue_sizes/   Cleaned data used for modeling (one folder per category)
Sports/ Theater/ ...     Raw monthly data files
transform.py             Cleaning and feature engineering functions
cleaning.py              Data quality check functions
check_all.py             Runs all checks on many files, writes cleaning_report.md
train_model.py           Builds features, trains and evaluates the models
backtest.py              Simulates buy/wait decisions on test events
results/                 Metrics, charts, trend table and backtest results
models/                  Saved trained model (price_model.joblib)
notes.md                 Data notes and cleaning plan
```

---

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy scikit-learn matplotlib joblib google-search-results

python3 train_model.py    # about 2 minutes
python3 backtest.py       # about 2 minutes
```

Outputs are written to `results/` and `models/`.

---

## Limitations and next steps

- Only about four months of data
- The model predicts one day ahead, not the best day to buy
- Sold-out events are not visible in the data
- Next steps: predict the lowest price before the event, add demand signals such as listing counts, and show a confidence level with each recommendation
