from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class BaseStrategy(ABC):
    """Abstract strategy interface returning target portfolio weights."""

    name: str = "base_strategy"

    @abstractmethod
    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        """
        Return a non-negative weight vector indexed by tickers.
        Sum of returned weights must be <= 1, remainder is cash.
        """


def sanitize_weights(raw_weights: pd.Series, tickers: pd.Index) -> pd.Series:
    """Project raw weights into the feasible set (long-only, no leverage)."""
    w = raw_weights.reindex(tickers).fillna(0.0).astype(float)
    w[w < 0] = 0.0
    total = float(w.sum())
    if total > 1.0:
        w = w / total
    return w


# Backward-compatible alias for older code paths.
Strategy = BaseStrategy

