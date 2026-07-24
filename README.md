# NBA MVP Predictor

A reproducible NBA MVP ranking model that predicts MVP vote share from player stats, team success, and historical voting patterns.

This started from a classic notebook-style walkthrough, then got rebuilt into a cleaner project with a package structure, command-line workflow, rolling backtests, and generated prediction reports.

## What it does

- Combines player box-score stats, team standings, and historical MVP vote share.
- Adds era-normalized features like points, assists, rebounds, steals, blocks, and threes relative to each season's league average.
- Trains a ridge regression model implemented with NumPy.
- Backtests season-by-season: train on past seasons, predict the next season, then compare the predicted top candidates to the actual MVP race.
- Exports repeatable reports to `reports/`.

Current processed dataset covers NBA seasons **1991 through 2021**.

## Current baseline

Rolling backtest from 1996–2021:

```text
Mean AP@5: 0.719
```

`AP@5` measures how well the model recovers the actual top-five MVP vote-getters in its predicted MVP ranking. Higher is better.

Example 2021 prediction:

| Predicted Rank | Player | Team | Predicted Share | Actual Share |
|---:|---|---|---:|---:|
| 1 | Giannis Antetokounmpo | MIL | 0.199 | 0.345 |
| 2 | Joel Embiid | PHI | 0.151 | 0.580 |
| 3 | Nikola Jokić | DEN | 0.144 | 0.961 |
| 4 | Luka Dončić | DAL | 0.143 | 0.042 |
| 5 | Stephen Curry | GSW | 0.141 | 0.449 |

The model correctly identifies the major contenders, but the baseline is still conservative about outlier playmaking/efficiency seasons like Jokić's 2021 MVP run. That gives the next modeling iteration a clear target.

## Project structure

```text
.
├── data/
│   └── processed/
│       ├── player_mvp_stats.csv
│       ├── mvp_votes.csv
│       ├── player_stats.csv
│       ├── team_standings.csv
│       └── team_abbreviations.csv
├── scripts/
│   └── run_backtest.py
├── src/
│   └── mvp_predictor/
│       ├── cli.py
│       ├── evaluation.py
│       ├── features.py
│       └── model.py
├── pyproject.toml
└── requirements.txt
```

## Quickstart

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the rolling backtest:

```bash
PYTHONPATH=src python -m mvp_predictor.cli backtest --start-season 1996
```

Predict a historical season:

```bash
PYTHONPATH=src python -m mvp_predictor.cli predict --season 2021 --rows 10
```

Or install the package locally:

```bash
pip install -e .
nba-mvp backtest --start-season 1996
nba-mvp predict --season 2021 --rows 10
```

## Next improvements

- Update the dataset beyond 2021 with a rate-limit-safe Basketball Reference pipeline.
- Add advanced metrics such as BPM, VORP, PER, true shooting, usage rate, and team seed.
- Compare ridge regression against tree-based models.
- Add a small Streamlit dashboard for exploring current MVP rankings.
- Add charts for feature weights, prediction errors, and season-by-season backtest performance.

## Inspiration and data

The original workflow was inspired by Dataquest's NBA MVP project walkthrough. This version restructures the idea into a more maintainable project and adds a reproducible command-line backtesting workflow.
