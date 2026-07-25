from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .evaluation import backtest, predict_season
from .features import prepare_stats


def _print_table(frame, columns: list[str], rows: int = 10) -> None:
    print(frame[columns].head(rows).to_string(index=False))


def run_backtest(args: argparse.Namespace) -> None:
    stats, predictors = prepare_stats(args.data)
    summary, predictions = backtest(stats, predictors, start_season=args.start_season, alpha=args.alpha, k=args.k)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    summary_path = output_dir / "backtest_summary.csv"
    predictions_path = output_dir / "backtest_predictions.csv"
    summary.to_csv(summary_path, index=False)
    predictions.to_csv(predictions_path, index=False)

    score_column = f"AP@{args.k}"
    print(f"Mean {score_column}: {summary[score_column].mean():.3f}")
    print(f"Winner accuracy: {summary['Winner Correct'].mean():.1%}")
    print(f"Top-3 winner coverage: {(summary['Actual MVP Predicted Rank'] <= 3).mean():.1%}")
    print()
    _print_table(summary, ["Year", score_column, "Predicted MVP", "Actual MVP"], rows=len(summary))
    print()
    print(f"Wrote {summary_path}")
    print(f"Wrote {predictions_path}")


def run_predict(args: argparse.Namespace) -> None:
    stats, predictors = prepare_stats(args.data)
    predictions = predict_season(stats, predictors, args.season, alpha=args.alpha)
    _print_table(
        predictions,
        ["Predicted_Rk", "Player", "Tm", "prediction", "Share", "PTS", "TRB", "AST", "W", "SRS"],
        rows=args.rows,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="NBA MVP vote-share prediction and backtesting.")
    parser.add_argument("--data", default="data/processed/player_mvp_stats.csv", help="Processed player/team/MVP dataset.")
    parser.add_argument("--alpha", type=float, default=0.1, help="Ridge regularization strength.")

    subparsers = parser.add_subparsers(dest="command", required=True)

    backtest_parser = subparsers.add_parser("backtest", help="Run rolling season-by-season backtests.")
    backtest_parser.add_argument("--start-season", type=int, default=1996)
    backtest_parser.add_argument("--k", type=int, default=5)
    backtest_parser.add_argument("--output-dir", default="reports")
    backtest_parser.set_defaults(func=run_backtest)

    predict_parser = subparsers.add_parser("predict", help="Rank MVP candidates for a historical season.")
    predict_parser.add_argument("--season", type=int, default=2021)
    predict_parser.add_argument("--rows", type=int, default=10)
    predict_parser.set_defaults(func=run_predict)

    return parser


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
