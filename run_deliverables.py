from __future__ import annotations

from pathlib import Path

import pandas as pd

from backtesting_system.data import load_close_price_matrix
from backtesting_system.engine import run_backtest
from backtesting_system.metrics import summarize_performance
from backtesting_system.reporting import save_backtest_artifacts
from backtesting_system.strategies.portfolio_strategies import (
    MomentumAndTrendInverseVolStrategy,
    ResidualMomentumInverseVolStrategy,
    SmaCrossEqualWeightStrategy,
    TopKMomentumEqualWeightStrategy,
    TopKMomentumInverseVolStrategy,
)
from backtesting_system.strategies.single_stock import (
    SingleStockBreakoutStrategy,
    SingleStockMeanReversionStrategy,
    SingleStockMomentumStrategy,
    SingleStockRsiReversionStrategy,
    SingleStockSmaCrossoverStrategy,
)


def summary_to_dict(summary: pd.DataFrame) -> dict[str, float]:
    return {row["metric"]: float(row["value"]) for _, row in summary.iterrows()}


def run_one(prices: pd.DataFrame, strategy, output_dir: Path) -> dict[str, float]:
    result = run_backtest(prices, strategy=strategy, initial_capital=1_000_000.0)
    summary = summarize_performance(result.nav, result.daily_returns)
    save_backtest_artifacts(
        nav=result.nav,
        pnl=result.pnl,
        daily_returns=result.daily_returns,
        weight_history=result.weight_history,
        summary=summary,
        metadata=result.metadata,
        output_dir=output_dir,
    )
    metrics = summary_to_dict(summary)
    metrics["strategy"] = strategy.name
    return metrics


def metrics_table(metrics_list: list[dict[str, float]]) -> str:
    df = pd.DataFrame(metrics_list)
    cols = [
        "strategy",
        "cumulative_return",
        "annualized_volatility",
        "sharpe_ratio",
        "max_drawdown",
        "win_rate",
    ]
    df = df[cols].sort_values("sharpe_ratio", ascending=False)
    header = "| strategy | cumulative_return | annualized_volatility | sharpe_ratio | max_drawdown | win_rate |"
    sep = "|---|---:|---:|---:|---:|---:|"
    rows = [
        f"| {r['strategy']} | {r['cumulative_return']:.4f} | {r['annualized_volatility']:.4f} | "
        f"{r['sharpe_ratio']:.4f} | {r['max_drawdown']:.4f} | {r['win_rate']:.4f} |"
        for _, r in df.iterrows()
    ]
    return "\n".join([header, sep, *rows])


def main() -> None:
    prices = load_close_price_matrix("nasdaq100_daily_5y.csv")
    out_root = Path("outputs/deliverables")
    out_root.mkdir(parents=True, exist_ok=True)

    # Deliverable 3: single stock (NVDA)
    nvda_prices = prices[["NVDA"]]
    single_stock_strategies = [
        SingleStockMomentumStrategy("NVDA", lookback_days=20),
        SingleStockMeanReversionStrategy("NVDA", lookback_days=5),
        SingleStockSmaCrossoverStrategy("NVDA", short_window=10, long_window=30),
        SingleStockRsiReversionStrategy("NVDA", rsi_window=14, oversold=30.0, overbought=70.0),
        SingleStockBreakoutStrategy("NVDA", breakout_window=20),
    ]
    d3_metrics = [
        run_one(nvda_prices, s, out_root / "deliverable3_single_stock" / s.name) for s in single_stock_strategies
    ]

    # Deliverable 4: portfolio construction
    d4_strategies = [
        TopKMomentumEqualWeightStrategy(lookback_days=30, k=10),
        TopKMomentumInverseVolStrategy(lookback_days=30, k=10, vol_window=20),
    ]
    d4_metrics = [run_one(prices, s, out_root / "deliverable4_portfolio" / s.name) for s in d4_strategies]

    # Deliverable 5: benchmark vs two new strategies
    benchmarks = [
        SmaCrossEqualWeightStrategy(short_window=20, long_window=50),
        TopKMomentumEqualWeightStrategy(lookback_days=30, k=10),
    ]
    new_strategies = [
        MomentumAndTrendInverseVolStrategy(lookback_days=100, k=8, short_window=20, long_window=100, vol_window=30),
        ResidualMomentumInverseVolStrategy(long_lookback=60, short_lookback=10, k=10, vol_window=20),
    ]
    d5_metrics = [run_one(prices, s, out_root / "deliverable5_competition" / s.name) for s in (benchmarks + new_strategies)]

    report_path = Path("outputs/deliverables/main_results.md")
    report_path.write_text(
        "\n".join(
            [
                "# Main Results for Deliverables 3-5",
                "",
                "## Deliverable 3: NVDA Single-Stock Strategy Evaluation",
                metrics_table(d3_metrics),
                "",
                "## Deliverable 4: Portfolio Construction Comparison",
                metrics_table(d4_metrics),
                "",
                "## Deliverable 5: Benchmarks vs New Strategies",
                metrics_table(d5_metrics),
                "",
            ]
        )
    )
    print(f"Saved results summary to: {report_path}")


if __name__ == "__main__":
    main()

