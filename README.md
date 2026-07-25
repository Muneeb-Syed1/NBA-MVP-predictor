# NBA MVP Predictor

A reproducible NBA MVP ranking model that estimates vote share from player production, team success, and historical voting patterns.

This project began from a notebook walkthrough and was rebuilt into a maintainable Python package with a rate-limit-conscious data updater, rolling backtests, generated reports, and an interactive dashboard.

## What it does

- Combines player box-score stats, team standings, and historical MVP voting.
- Adds era-normalized ratios, within-season percentiles, and candidate-profile interactions.
- Trains a NumPy ridge regression model to estimate MVP vote share.
- Backtests chronologically: every season is predicted using only earlier seasons.
- Reports top-five ranking quality, top-three winner coverage, and exact-winner accuracy separately.
- Exports results to a recruiter-friendly web dashboard.

The processed dataset covers NBA seasons **1991 through 2026**, including the completed 2025–26 season.

## Current performance

Rolling backtest from 1996–2026:

```text
Mean AP@5:           0.798
Top-3 MVP coverage:  71.0%
Exact winner:        35.5%
```

`AP@5` measures how well the model recovers the actual top-five MVP vote-getters in its predicted ranking. It is the primary metric because this is a candidate-ranking and vote-share model, not a guaranteed winner picker.

Example 2025–26 result:

| Predicted Rank | Player | Team | Predicted Share | Actual Share |
|---:|---|---|---:|---:|
| 1 | Luka Dončić | LAL | 0.208 | 0.250 |
| 2 | Nikola Jokić | DEN | 0.189 | 0.634 |
| 3 | Shai Gilgeous-Alexander | OKC | 0.187 | 0.939 |
| 4 | Giannis Antetokounmpo | MIL | 0.166 | 0.000 |
| 5 | Victor Wembanyama | SAS | 0.147 | 0.569 |

Shai Gilgeous-Alexander won the award. The model placed the real winner third and recovered four of the actual top-five vote-getters in its top five.

## Project structure

```text
.
├── dashboard/                  # Interactive web dashboard
├── data/processed/             # Versioned modeling datasets
├── scripts/
│   ├── export_dashboard_data.py
│   ├── run_backtest.py
│   └── update_data.py
├── src/mvp_predictor/
│   ├── cli.py
│   ├── evaluation.py
│   ├── features.py
│   └── model.py
├── pyproject.toml
└── requirements.txt
```

## Quickstart

```bash
pip install -r requirements.txt
python scripts/run_backtest.py backtest --start-season 1996
python scripts/run_backtest.py predict --season 2026 --rows 10
```

Or install the package locally:

```bash
pip install -e .
nba-mvp backtest --start-season 1996
nba-mvp predict --season 2026 --rows 10
```

Refresh data and dashboard results:

```bash
python scripts/update_data.py --start-season 2022 --end-season 2026
python scripts/run_backtest.py backtest --start-season 1996
python scripts/export_dashboard_data.py
```

## Dashboard

[Open the live MVP dashboard](https://muneeb-nba-mvp-model.sneeb.chatgpt.site)

The dashboard lets you switch seasons, compare the model favorite with the actual winner, inspect the top-10 candidate board, and review recent AP@5 performance. Its source and deployment configuration live in `dashboard/`.

## Next improvements

- Add advanced metrics such as BPM, VORP, PER, true shooting, usage rate, and team seed.
- Compare ridge regression against tree-based and learning-to-rank models.
- Add uncertainty intervals and calibration analysis.

## Inspiration and data

The original workflow was inspired by Dataquest's NBA MVP project walkthrough. The project uses historical tables from Basketball Reference and verifies award winners against NBA.com.
