from __future__ import annotations

import argparse
from pathlib import Path

from backtesting_system.data import load_close_price_matrix
from backtesting_system.engine import run_backtest
from backtesting_system.metrics import summarize_performance
from backtesting_system.reporting import save_backtest_artifacts
from backtesting_system.strategies.equal_weight import EqualWeightStrategy
from backtesting_system.strategies.mean_reversion import MeanReversionBottomKStrategy
from backtesting_system.strategies.momentum import MomentumTopKStrategy


def build_strategy(args: argparse.Namespace):
    if args.strategy == "equal_weight":
        return EqualWeightStrategy()
    if args.strategy == "momentum":
        return MomentumTopKStrategy(lookback_days=args.lookback, top_k=args.k)
    if args.strategy == "mean_reversion":
        return MeanReversionBottomKStrategy(lookback_days=args.lookback, bottom_k=args.k)
    raise ValueError(f"Unsupported strategy: {args.strategy}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run daily-close backtest.")
    parser.add_argument("--data", type=str, default="nasdaq100_daily_5y.csv")
    parser.add_argument(
        "--strategy",
        type=str,
        default="equal_weight",
        choices=["equal_weight", "momentum", "mean_reversion"],
    )
    parser.add_argument("--initial-capital", type=float, default=1_000_000.0)
    parser.add_argument("--lookback", type=int, default=20)
    parser.add_argument("--k", type=int, default=10)
    parser.add_argument("--output-dir", type=str, default="outputs/latest")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    strategy = build_strategy(args)
    close_prices = load_close_price_matrix(args.data)

    result = run_backtest(
        close_prices=close_prices,
        strategy=strategy,
        initial_capital=args.initial_capital,
    )
    summary = summarize_performance(result.nav, result.daily_returns)
    artifacts = save_backtest_artifacts(
        nav=result.nav,
        pnl=result.pnl,
        daily_returns=result.daily_returns,
        weight_history=result.weight_history,
        summary=summary,
        metadata=result.metadata,
        output_dir=Path(args.output_dir),
    )

    print(f"Strategy: {result.metadata['strategy_name']}")
    print(f"Final PnL: {result.pnl.iloc[-1]:,.2f}")
    print(summary.to_string(index=False))
    print("Saved artifacts:")
    for key, path in artifacts.items():
        print(f"  - {key}: {path}")


if __name__ == "__main__":
    main()

