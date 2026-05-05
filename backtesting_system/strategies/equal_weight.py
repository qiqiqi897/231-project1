from __future__ import annotations

import pandas as pd

from backtesting_system.strategy_base import BaseStrategy


class EqualWeightStrategy(BaseStrategy):
    name = "equal_weight"

    def compute_weights(self, current_data: pd.DataFrame) -> pd.Series:
        n = current_data.shape[1]
        return pd.Series(1.0 / n, index=current_data.columns)

