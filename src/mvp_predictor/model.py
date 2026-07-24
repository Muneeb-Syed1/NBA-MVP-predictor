from __future__ import annotations

import numpy as np
import pandas as pd


class RidgeRegressor:
    """Small NumPy ridge regressor with feature standardization.

    The original reference project used scikit-learn. This implementation keeps
    the baseline reproducible even in minimal environments while preserving the
    same modeling idea: predict MVP vote share from player and team statistics.
    """

    def __init__(self, alpha: float = 0.1) -> None:
        self.alpha = alpha
        self.mean_: pd.Series | None = None
        self.scale_: pd.Series | None = None
        self.coef_: np.ndarray | None = None
        self.predictors_: list[str] | None = None

    def fit(self, train: pd.DataFrame, predictors: list[str], target: str = "Share") -> "RidgeRegressor":
        self.predictors_ = predictors
        x = train[predictors].astype(float)
        y = train[target].astype(float).to_numpy()

        self.mean_ = x.mean()
        self.scale_ = x.std(ddof=0).replace(0, 1)
        x_scaled = ((x - self.mean_) / self.scale_).to_numpy()
        x_design = np.column_stack([np.ones(x_scaled.shape[0]), x_scaled])

        penalty = np.eye(x_design.shape[1]) * self.alpha
        penalty[0, 0] = 0.0
        self.coef_ = np.linalg.solve(x_design.T @ x_design + penalty, x_design.T @ y)
        return self

    def predict(self, frame: pd.DataFrame) -> np.ndarray:
        if self.mean_ is None or self.scale_ is None or self.coef_ is None or self.predictors_ is None:
            raise RuntimeError("Model must be fit before calling predict().")

        x = frame[self.predictors_].astype(float)
        x_scaled = ((x - self.mean_) / self.scale_).to_numpy()
        x_design = np.column_stack([np.ones(x_scaled.shape[0]), x_scaled])
        return np.clip(x_design @ self.coef_, 0, 1)
