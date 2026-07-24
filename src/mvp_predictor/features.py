from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


BASE_PREDICTORS = [
    "Age",
    "G",
    "GS",
    "MP",
    "FG",
    "FGA",
    "FG%",
    "3P",
    "3PA",
    "3P%",
    "2P",
    "2PA",
    "2P%",
    "eFG%",
    "FT",
    "FTA",
    "FT%",
    "ORB",
    "DRB",
    "TRB",
    "AST",
    "STL",
    "BLK",
    "TOV",
    "PF",
    "PTS",
    "W",
    "L",
    "W/L%",
    "GB",
    "PS/G",
    "PA/G",
    "SRS",
]

RATIO_FEATURES = ["PTS", "AST", "STL", "BLK", "3P", "TRB", "WS/48"]
PERCENTILE_FEATURES = ["PTS", "TRB", "AST", "STL", "BLK", "eFG%", "W/L%", "SRS", "G"]


def load_stats(path: str | Path = "data/processed/player_mvp_stats.csv") -> pd.DataFrame:
    """Load and normalize the modeling dataset."""
    stats = pd.read_csv(path)
    stats = stats.drop(columns=[c for c in stats.columns if c.startswith("Unnamed")], errors="ignore")

    for column in stats.columns:
        if column not in {"Player", "Pos", "Tm", "Team"}:
            stats[column] = pd.to_numeric(stats[column], errors="coerce")

    stats = stats.fillna(0)
    return stats


def add_relative_features(stats: pd.DataFrame) -> pd.DataFrame:
    """Add era-normalized per-season stat ratios.

    MVP voting is highly context-dependent: 30 PPG in one era does not mean the
    exact same thing as 30 PPG in another. These features compare each player to
    the league average for that season.
    """
    stats = stats.copy()
    available = [feature for feature in RATIO_FEATURES if feature in stats.columns]

    for feature in available:
        means = stats.groupby("Year")[feature].transform("mean").replace(0, np.nan)
        stats[f"{feature}_R"] = (stats[feature] / means).replace([np.inf, -np.inf], 0).fillna(0)

    return stats


def add_candidate_profile_features(stats: pd.DataFrame) -> pd.DataFrame:
    """Add within-season ranks and MVP-style stat/team interactions."""
    stats = stats.copy()
    available = [feature for feature in PERCENTILE_FEATURES if feature in stats.columns]
    for feature in available:
        stats[f"{feature}_PCTL"] = stats.groupby("Year")[feature].rank(pct=True)

    required = {"PTS_PCTL", "AST_PCTL", "TRB_PCTL", "eFG%_PCTL", "W/L%_PCTL"}
    if required.issubset(stats.columns):
        stats["OFFENSIVE_PROFILE"] = (
            0.50 * stats["PTS_PCTL"]
            + 0.22 * stats["AST_PCTL"]
            + 0.15 * stats["TRB_PCTL"]
            + 0.13 * stats["eFG%_PCTL"]
        )
        stats["MVP_PROFILE"] = stats["OFFENSIVE_PROFILE"] * (
            0.45 + 0.55 * stats["W/L%_PCTL"]
        )
        stats["PTS_TEAM_INTERACTION"] = stats["PTS_PCTL"] * stats["W/L%_PCTL"]

    return stats


def get_predictors(stats: pd.DataFrame) -> list[str]:
    """Return the predictor columns that exist in the current dataset."""
    engineered = [
        column
        for column in stats.columns
        if column.endswith("_R")
        or column.endswith("_PCTL")
        or column in {"OFFENSIVE_PROFILE", "MVP_PROFILE", "PTS_TEAM_INTERACTION"}
    ]
    return [column for column in BASE_PREDICTORS + engineered if column in stats.columns]


def prepare_stats(path: str | Path = "data/processed/player_mvp_stats.csv") -> tuple[pd.DataFrame, list[str]]:
    stats = add_candidate_profile_features(add_relative_features(load_stats(path)))
    return stats, get_predictors(stats)
