from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class PortfolioState:
    cash: float
    shares: pd.Series

    def value(self, prices: pd.Series) -> float:
        return float(self.cash + (self.shares * prices).sum())

    def rebalance_to_weights(self, prices: pd.Series, target_weights: pd.Series) -> None:
        portfolio_value = self.value(prices)
        target_dollars = target_weights * portfolio_value
        target_shares = target_dollars / prices
        delta_shares = target_shares - self.shares
        traded_notional = float((delta_shares * prices).sum())
        self.cash -= traded_notional
        self.shares = target_shares

