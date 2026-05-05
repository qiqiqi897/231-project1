# Daily Close Backtesting System (Nasdaq-100, 5Y)

This project implements a daily-close backtesting simulation framework for 101 Nasdaq-100 stocks.

## What it supports

- Daily-close decision and execution loop.
- Long-only, no-leverage allocation constraints.
- Strategy decisions based only on historical data up to current close (no lookahead).
- Pluggable strategy interface for adding new strategies with minimal engine changes.
- Standardized outputs: NAV curve, daily returns, weight history, summary table, experiment log.

## Project structure

- `run_backtest.py` - entry point (CLI).
- `backtesting_system/data.py` - dataset loading and close-price matrix construction.
- `backtesting_system/strategy_base.py` - `BaseStrategy` interface (`compute_weights(current_data)`) and weight sanitization.
- `backtesting_system/engine.py` - core backtest loop and portfolio simulation.
- `backtesting_system/portfolio.py` - portfolio state and rebalancing logic.
- `backtesting_system/metrics.py` - performance metrics.
- `backtesting_system/reporting.py` - artifact export and NAV plotting.
- `backtesting_system/strategies/` - strategy implementations.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run backtest

```bash
python3 run_backtest.py \
  --data nasdaq100_daily_5y.csv \
  --strategy equal_weight \
  --initial-capital 1000000 \
  --output-dir outputs/equal_weight
```

### Strategy choices

- `equal_weight`
- `momentum` (uses `--lookback` and `--k`)
- `mean_reversion` (uses `--lookback` and `--k`)

Example:

```bash
python3 run_backtest.py \
  --data nasdaq100_daily_5y.csv \
  --strategy momentum \
  --lookback 20 \
  --k 10 \
  --output-dir outputs/momentum_20d_top10
```

## Run Deliverables 3-5 experiment suite

```bash
python3 run_deliverables.py
```

This command produces:

- per-strategy artifacts under `outputs/deliverables/`
- consolidated tables at `outputs/deliverables/main_results.md`

## Standard output artifacts

For each run, the output directory contains:

- `nav.csv`
- `pnl.csv`
- `daily_returns.csv`
- `weights.csv`
- `summary.csv`
- `nav_curve.png`
- `experiment_log.json`

## Add a new strategy

1. Create a new class under `backtesting_system/strategies/` inheriting `BaseStrategy`.
2. Implement `compute_weights(current_data: pd.DataFrame) -> pd.Series`.
3. Register it in `build_strategy()` in `run_backtest.py`.

That is enough; no engine rewrite is needed.