from __future__ import annotations

import pandas as pd

from backtesting_system.strategy_base import BaseStrategy


def _safe_inverse_vol_weights(current_data: pd.DataFrame, selected: pd.Index, vol_window: int) -> pd.Series:
    vols = current_data[selected].pct_change().tail(vol_window).std(ddof=0)
    vols = vols.replace(0.0, pd.NA).dropna()
    if vols.empty:
        return pd.Series(1.0 / len(selected), index=selected)
    inv_vol = 1.0 / vols
    return inv_vol / inv_vol.sum()


class SmaCrossEqualWeightStrategy(BaseStrategy):
    """Benchmark 1: select stocks with SMA(short) > SMA(long), equal weight."""

    name = "benchmark_sma_cross_equal_weight"

    def __init__(self, short_window: int = 20, long_window: int = 50) -> None:
        self.short_window = short_window
        self.long_window = long_window

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        tickers = current_data.columns
        weights = pd.Series(0.0, index=tickers)
        if len(current_data) < self.long_window:
            return weights
        short_ma = current_data.iloc[-self.short_window :].mean()
        long_ma = current_data.iloc[-self.long_window :].mean()
        selected = short_ma[short_ma > long_ma].index
        if len(selected) == 0:
            return weights
        weights.loc[selected] = 1.0 / len(selected)
        return weights


class TopKMomentumEqualWeightStrategy(BaseStrategy):
    """Benchmark 2: select top-K trailing return stocks, equal weight."""

    name = "benchmark_topk_momentum_equal_weight"

    def __init__(self, lookback_days: int = 30, k: int = 10) -> None:
        self.lookback_days = lookback_days
        self.k = k

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        tickers = current_data.columns
        weights = pd.Series(0.0, index=tickers)
        if len(current_data) <= self.lookback_days:
            return weights
        ret = current_data.iloc[-1] / current_data.iloc[-(self.lookback_days + 1)] - 1.0
        selected = ret.nlargest(self.k).index
        weights.loc[selected] = 1.0 / len(selected)
        return weights


class TopKMomentumInverseVolStrategy(BaseStrategy):
    """Deliverable 4 risk-adjusted portfolio: top-K momentum with inverse-vol weights."""

    name = "topk_momentum_inverse_vol"

    def __init__(self, lookback_days: int = 30, k: int = 10, vol_window: int = 20) -> None:
        self.lookback_days = lookback_days
        self.k = k
        self.vol_window = vol_window

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        tickers = current_data.columns
        weights = pd.Series(0.0, index=tickers)
        if len(current_data) <= max(self.lookback_days, self.vol_window):
            return weights
        ret = current_data.iloc[-1] / current_data.iloc[-(self.lookback_days + 1)] - 1.0
        selected = ret.nlargest(self.k).index
        selected_weights = _safe_inverse_vol_weights(current_data, selected, self.vol_window)
        weights.loc[selected_weights.index] = selected_weights.values
        return weights


class MomentumAndTrendInverseVolStrategy(BaseStrategy):
    """New strategy 1: momentum + SMA trend filter + inverse-vol weighting."""

    name = "new_momentum_trend_inverse_vol"

    def __init__(
        self,
        lookback_days: int = 60,
        k: int = 12,
        short_window: int = 20,
        long_window: int = 100,
        vol_window: int = 20,
    ) -> None:
        self.lookback_days = lookback_days
        self.k = k
        self.short_window = short_window
        self.long_window = long_window
        self.vol_window = vol_window

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        tickers = current_data.columns
        weights = pd.Series(0.0, index=tickers)
        min_hist = max(self.lookback_days, self.long_window, self.vol_window)
        if len(current_data) <= min_hist:
            return weights

        trailing = current_data.iloc[-1] / current_data.iloc[-(self.lookback_days + 1)] - 1.0
        short_ma = current_data.iloc[-self.short_window :].mean()
        long_ma = current_data.iloc[-self.long_window :].mean()
        in_trend = short_ma[short_ma > long_ma].index

        candidates = trailing.loc[in_trend]
        if candidates.empty:
            return weights
        selected = candidates.nlargest(self.k).index
        selected_weights = _safe_inverse_vol_weights(current_data, selected, self.vol_window)
        weights.loc[selected_weights.index] = selected_weights.values
        return weights


class ResidualMomentumInverseVolStrategy(BaseStrategy):
    """New strategy 2: momentum minus mean-reversion penalty, inverse-vol weighted."""

    name = "new_residual_momentum_inverse_vol"

    def __init__(self, long_lookback: int = 60, short_lookback: int = 10, k: int = 10, vol_window: int = 20) -> None:
        self.long_lookback = long_lookback
        self.short_lookback = short_lookback
        self.k = k
        self.vol_window = vol_window

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        tickers = current_data.columns
        weights = pd.Series(0.0, index=tickers)
        min_hist = max(self.long_lookback, self.short_lookback, self.vol_window)
        if len(current_data) <= min_hist:
            return weights

        long_ret = current_data.iloc[-1] / current_data.iloc[-(self.long_lookback + 1)] - 1.0
        short_ret = current_data.iloc[-1] / current_data.iloc[-(self.short_lookback + 1)] - 1.0
        score = long_ret - 0.5 * short_ret
        selected = score.nlargest(self.k).index
        selected_weights = _safe_inverse_vol_weights(current_data, selected, self.vol_window)
        weights.loc[selected_weights.index] = selected_weights.values
        return weights

