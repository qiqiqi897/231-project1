from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from .portfolio import PortfolioState
from .strategy_base import BaseStrategy, sanitize_weights


@dataclass
class BacktestResult:
    nav: pd.Series
    pnl: pd.Series
    daily_returns: pd.Series
    weight_history: pd.DataFrame
    metadata: dict[str, Any]


def run_backtest(
    close_prices: pd.DataFrame,
    strategy: BaseStrategy,
    initial_capital: float = 1_000_000.0,
) -> BacktestResult:
    tickers = close_prices.columns
    dates = close_prices.index

    state = PortfolioState(
        cash=float(initial_capital),
        shares=pd.Series(0.0, index=tickers, dtype=float),
    )

    nav_records: list[float] = []
    weight_records: list[pd.Series] = []

    for i, date in enumerate(dates):
        prices_t = close_prices.loc[date]
        current_nav = state.value(prices_t)

        history = close_prices.iloc[: i + 1]
        raw_weights = strategy.compute_weights(history)
        target_weights = sanitize_weights(raw_weights, tickers)
        state.rebalance_to_weights(prices_t, target_weights)

        nav_records.append(current_nav)
        weight_records.append(target_weights.rename(date))

    nav = pd.Series(nav_records, index=dates, name="nav")
    pnl = (nav - initial_capital).rename("pnl")
    daily_returns = nav.pct_change().fillna(0.0).rename("daily_return")
    weight_history = pd.DataFrame(weight_records, index=dates)

    return BacktestResult(
        nav=nav,
        pnl=pnl,
        daily_returns=daily_returns,
        weight_history=weight_history,
        metadata={
            "strategy_name": strategy.name,
            "initial_capital": initial_capital,
            "start_date": str(dates.min().date()),
            "end_date": str(dates.max().date()),
            "num_days": int(len(dates)),
            "num_assets": int(len(tickers)),
        },
    )

