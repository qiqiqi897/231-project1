from __future__ import annotations

import pandas as pd

from backtesting_system.strategy_base import BaseStrategy


class MomentumTopKStrategy(BaseStrategy):
    name = "momentum_topk"

    def __init__(self, lookback_days: int = 20, top_k: int = 10) -> None:
        self.lookback_days = lookback_days
        self.top_k = top_k

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        tickers = current_data.columns
        if len(current_data) <= self.lookback_days:
            return pd.Series(0.0, index=tickers)

        ret = current_data.iloc[-1] / current_data.iloc[-(self.lookback_days + 1)] - 1.0
        winners = ret.nlargest(self.top_k).index
        weights = pd.Series(0.0, index=tickers)
        weights.loc[winners] = 1.0 / len(winners)
        return weights

