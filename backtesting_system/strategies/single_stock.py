from __future__ import annotations

import pandas as pd

from backtesting_system.strategy_base import BaseStrategy


class SingleStockMomentumStrategy(BaseStrategy):
    name = "single_stock_momentum"

    def __init__(self, ticker: str, lookback_days: int = 20) -> None:
        self.ticker = ticker
        self.lookback_days = lookback_days

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        weights = pd.Series(0.0, index=current_data.columns)
        if len(current_data) <= self.lookback_days:
            return weights
        ret = current_data[self.ticker].iloc[-1] / current_data[self.ticker].iloc[-(self.lookback_days + 1)] - 1.0
        if ret > 0:
            weights[self.ticker] = 1.0
        return weights


class SingleStockMeanReversionStrategy(BaseStrategy):
    name = "single_stock_mean_reversion"

    def __init__(self, ticker: str, lookback_days: int = 5) -> None:
        self.ticker = ticker
        self.lookback_days = lookback_days

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        weights = pd.Series(0.0, index=current_data.columns)
        if len(current_data) <= self.lookback_days:
            return weights
        ret = current_data[self.ticker].iloc[-1] / current_data[self.ticker].iloc[-(self.lookback_days + 1)] - 1.0
        if ret < 0:
            weights[self.ticker] = 1.0
        return weights


class SingleStockSmaCrossoverStrategy(BaseStrategy):
    name = "single_stock_sma_crossover"

    def __init__(self, ticker: str, short_window: int = 10, long_window: int = 30) -> None:
        self.ticker = ticker
        self.short_window = short_window
        self.long_window = long_window

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        weights = pd.Series(0.0, index=current_data.columns)
        if len(current_data) < self.long_window:
            return weights
        px = current_data[self.ticker]
        short_ma = px.iloc[-self.short_window :].mean()
        long_ma = px.iloc[-self.long_window :].mean()
        if short_ma > long_ma:
            weights[self.ticker] = 1.0
        return weights


class SingleStockRsiReversionStrategy(BaseStrategy):
    name = "single_stock_rsi_reversion"

    def __init__(self, ticker: str, rsi_window: int = 14, oversold: float = 30.0, overbought: float = 70.0) -> None:
        self.ticker = ticker
        self.rsi_window = rsi_window
        self.oversold = oversold
        self.overbought = overbought

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        weights = pd.Series(0.0, index=current_data.columns)
        if len(current_data) <= self.rsi_window:
            return weights
        px = current_data[self.ticker]
        delta = px.diff().dropna()
        gain = delta.clip(lower=0.0).tail(self.rsi_window).mean()
        loss = (-delta.clip(upper=0.0)).tail(self.rsi_window).mean()
        if loss == 0:
            rsi = 100.0
        else:
            rs = gain / loss
            rsi = 100.0 - (100.0 / (1.0 + rs))

        if rsi < self.oversold:
            weights[self.ticker] = 1.0
        elif rsi > self.overbought:
            weights[self.ticker] = 0.0
        return weights


class SingleStockBreakoutStrategy(BaseStrategy):
    name = "single_stock_breakout"

    def __init__(self, ticker: str, breakout_window: int = 20) -> None:
        self.ticker = ticker
        self.breakout_window = breakout_window

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        weights = pd.Series(0.0, index=current_data.columns)
        if len(current_data) <= self.breakout_window:
            return weights
        px = current_data[self.ticker]
        prev_high = px.iloc[-(self.breakout_window + 1) : -1].max()
        if px.iloc[-1] > prev_high:
            weights[self.ticker] = 1.0
        return weights

