"""Export compact model results for the static dashboard."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def main() -> None:
    summary = pd.read_csv("reports/backtest_summary.csv")
    predictions = pd.read_csv("reports/backtest_predictions.csv")

    seasons = []
    for _, row in summary.sort_values("Year", ascending=False).iterrows():
        year = int(row["Year"])
        season_predictions = predictions[predictions["Year"] == year].nsmallest(10, "Predicted_Rk")
        seasons.append(
            {
                "year": year,
                "label": f"{year - 1}–{str(year)[-2:]}",
                "ap5": round(float(row["AP@5"]), 3),
                "predictedMvp": row["Predicted MVP"],
                "actualMvp": row["Actual MVP"],
                "winnerCorrect": bool(row["Winner Correct"]),
                "actualMvpPredictedRank": int(row["Actual MVP Predicted Rank"]),
                "candidates": [
                    {
                        "predictedRank": int(candidate["Predicted_Rk"]),
                        "actualRank": int(candidate["Actual_Rk"]),
                        "player": candidate["Player"],
                        "team": candidate["Tm"],
                        "prediction": round(float(candidate["prediction"]), 4),
                        "share": round(float(candidate["Share"]), 4),
                        "points": round(float(candidate["PTS"]), 1),
                        "rebounds": round(float(candidate["TRB"]), 1),
                        "assists": round(float(candidate["AST"]), 1),
                        "wins": int(candidate["W"]),
                    }
                    for _, candidate in season_predictions.iterrows()
                ],
            }
        )

    payload = {
        "generatedThrough": int(summary["Year"].max()),
        "metrics": {
            "meanAp5": round(float(summary["AP@5"].mean()), 3),
            "winnerAccuracy": round(float(summary["Winner Correct"].mean()), 3),
            "top3Coverage": round(float((summary["Actual MVP Predicted Rank"] <= 3).mean()), 3),
            "seasonsTested": int(len(summary)),
        },
        "seasons": seasons,
    }

    output = Path("dashboard/public/data.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
