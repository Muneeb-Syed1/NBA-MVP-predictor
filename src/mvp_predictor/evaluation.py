from __future__ import annotations

import pandas as pd

from .model import RidgeRegressor


def add_ranks(predictions: pd.DataFrame) -> pd.DataFrame:
    ranked = predictions.copy()
    ranked = ranked.sort_values("prediction", ascending=False)
    ranked["Predicted_Rk"] = range(1, len(ranked) + 1)
    ranked = ranked.sort_values("Share", ascending=False)
    ranked["Actual_Rk"] = range(1, len(ranked) + 1)
    ranked["Rank_Diff"] = ranked["Actual_Rk"] - ranked["Predicted_Rk"]
    return ranked.sort_values("Predicted_Rk")


def average_precision_at_k(predictions: pd.DataFrame, k: int = 5) -> float:
    actual = predictions.sort_values("Share", ascending=False).head(k)
    predicted = predictions.sort_values("prediction", ascending=False)

    if actual["Share"].sum() == 0:
        return 0.0

    precisions: list[float] = []
    found = 0
    for seen, (_, row) in enumerate(predicted.iterrows(), start=1):
        if row["Player"] in actual["Player"].values:
            found += 1
            precisions.append(found / seen)
        if found == k:
            break

    return sum(precisions) / k


def predict_season(
    stats: pd.DataFrame,
    predictors: list[str],
    season: int,
    alpha: float = 0.1,
) -> pd.DataFrame:
    train = stats[stats["Year"] < season]
    test = stats[stats["Year"] == season]

    if train.empty:
        raise ValueError(f"No training seasons found before {season}.")
    if test.empty:
        raise ValueError(f"No rows found for season {season}.")

    model = RidgeRegressor(alpha=alpha).fit(train, predictors)
    predictions = test[["Player", "Tm", "Team", "Year", "Share", "PTS", "TRB", "AST", "W", "SRS"]].copy()
    predictions["prediction"] = model.predict(test)
    return add_ranks(predictions)


def backtest(
    stats: pd.DataFrame,
    predictors: list[str],
    start_season: int | None = None,
    alpha: float = 0.1,
    k: int = 5,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    seasons = sorted(int(year) for year in stats["Year"].unique())
    if start_season is None:
        start_season = seasons[min(5, len(seasons) - 1)]

    season_rows = []
    all_predictions = []
    for season in [year for year in seasons if year >= start_season]:
        predictions = predict_season(stats, predictors, season, alpha=alpha)
        score = average_precision_at_k(predictions, k=k)
        season_rows.append(
            {
                "Year": season,
                f"AP@{k}": score,
                "Predicted MVP": predictions.iloc[0]["Player"],
                "Actual MVP": predictions.sort_values("Share", ascending=False).iloc[0]["Player"],
                "Winner Correct": predictions.iloc[0]["Player"]
                == predictions.sort_values("Share", ascending=False).iloc[0]["Player"],
                "Actual MVP Predicted Rank": int(
                    predictions.sort_values("Share", ascending=False).iloc[0]["Predicted_Rk"]
                ),
            }
        )
        all_predictions.append(predictions)

    summary = pd.DataFrame(season_rows)
    return summary, pd.concat(all_predictions, ignore_index=True)
