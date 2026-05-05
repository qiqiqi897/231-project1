from __future__ import annotations

import pandas as pd

from backtesting_system.strategy_base import BaseStrategy


class MeanReversionBottomKStrategy(BaseStrategy):
    name = "mean_reversion_bottomk"

    def __init__(self, lookback_days: int = 20, bottom_k: int = 10) -> None:
        self.lookback_days = lookback_days
        self.bottom_k = bottom_k

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        tickers = current_data.columns
        if len(current_data) <= self.lookback_days:
            return pd.Series(0.0, index=tickers)

        ret = current_data.iloc[-1] / current_data.iloc[-(self.lookback_days + 1)] - 1.0
        losers = ret.nsmallest(self.bottom_k).index
        weights = pd.Series(0.0, index=tickers)
        weights.loc[losers] = 1.0 / len(losers)
        return weights

