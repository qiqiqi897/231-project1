from __future__ import annotations

import numpy as np
import pandas as pd


def max_drawdown(nav: pd.Series) -> float:
    running_max = nav.cummax()
    dd = nav / running_max - 1.0
    return float(dd.min())


def summarize_performance(nav: pd.Series, daily_returns: pd.Series) -> pd.DataFrame:
    trading_days = 252
    total_return = float(nav.iloc[-1] / nav.iloc[0] - 1.0)
    ann_return = float((1.0 + total_return) ** (trading_days / len(nav)) - 1.0)
    vol = float(daily_returns.std(ddof=0) * np.sqrt(trading_days))
    mean_daily_ret = float(daily_returns.mean())
    sharpe = (mean_daily_ret / daily_returns.std(ddof=0) * np.sqrt(trading_days)) if vol > 0 else np.nan
    mdd = max_drawdown(nav)
    win_rate = float((daily_returns > 0).mean())

    summary = pd.DataFrame(
        {
            "metric": [
                "start_nav",
                "end_nav",
                "cumulative_return",
                "annualized_return",
                "annualized_volatility",
                "sharpe_ratio",
                "max_drawdown",
                "win_rate",
            ],
            "value": [
                float(nav.iloc[0]),
                float(nav.iloc[-1]),
                total_return,
                ann_return,
                vol,
                sharpe,
                mdd,
                win_rate,
            ],
        }
    )
    return summary

