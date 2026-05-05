# Project Report: Daily-Close Backtesting System

## 1) Assumptions and design choices

- Universe: 101 Nasdaq-100 constituents from `nasdaq100_daily_5y.csv`.
- Frequency: daily close only; one decision and one rebalance per trading day.
- Information set: all historical close prices up to and including current day.
- Constraints: long-only (`w_i >= 0`), no leverage (`sum(w_i) <= 1`), cash allowed.
- Execution model: trades execute at same-day close; no transaction cost/slippage in baseline.

## 2) System structure and module interactions

- Data Loader (`backtesting_system/data.py`)
  - Reads CSV and builds date x ticker close-price matrix.
- Strategy Layer (`backtesting_system/strategy_base.py` + `strategies/`)
  - Engine and strategy are separated through `BaseStrategy`.
  - `BaseStrategy` defines abstract method `compute_weights(current_data)`.
  - Strategy receives historical prices and outputs target weights.
- Engine (`backtesting_system/engine.py`)
  - Iterates through trading days.
  - Evaluates current portfolio at close.
  - Calls strategy with historical data up to day t.
  - Rebalances portfolio to strategy target.
  - Tracks daily Portfolio Value, computes PnL and NAV series, and records weights.
- Metrics (`backtesting_system/metrics.py`)
  - Computes total return, annualized return/volatility, Sharpe, max drawdown.
- Reporting (`backtesting_system/reporting.py`)
  - Saves CSV outputs, plot, and JSON experiment log.

## 3) Result interpretation and evaluation

Use `summary.csv`, `nav_curve.png`, and `pnl.csv` as primary outputs:

- Total Return: net growth over full period.
- Annualized Return: normalized growth rate per year.
- Annualized Volatility: risk proxy from daily return dispersion.
- Sharpe Ratio: return per unit of volatility.
- Max Drawdown: worst peak-to-trough loss.

Compare strategies using same date range, universe, and capital assumptions.

## 4) Strategies implemented and tested

- Equal Weight
  - Invests equally across all stocks.
- Momentum Top-K
  - Picks top-k winners over lookback window and equal-weights them.
- Mean Reversion Bottom-K
  - Picks bottom-k losers over lookback window and equal-weights them.

## 5) Reproducibility

1. Install dependencies from `requirements.txt`.
2. Run `python3 run_backtest.py` with desired strategy config.
3. Inspect artifacts in the specified output directory.

## 6) Deliverable 3: Strategy Evaluation for Single Stock (NVDA)

In this section, the stock universe is restricted to `NVDA` only.  
The tested strategies include momentum, mean reversion, and three additional variants:

- `single_stock_momentum` (20-day return > 0 -> long NVDA, else cash)
- `single_stock_mean_reversion` (5-day return < 0 -> long NVDA, else cash)
- `single_stock_sma_crossover` (SMA(10) > SMA(30) -> long NVDA)
- `single_stock_rsi_reversion` (RSI(14) oversold entry rule)
- `single_stock_breakout` (20-day breakout entry rule)

Main backtesting metrics:


| strategy                    | cumulative_return | annualized_volatility | sharpe_ratio | max_drawdown | win_rate |
| --------------------------- | ----------------- | --------------------- | ------------ | ------------ | -------- |
| single_stock_rsi_reversion  | 0.4820            | 0.1906                | 1.1704       | -0.0736      | 0.0229   |
| single_stock_mean_reversion | 0.3172            | 0.3658                | 0.5753       | -0.2885      | 0.2370   |
| single_stock_momentum       | -0.0125           | 0.3272                | 0.1478       | -0.4121      | 0.3015   |
| single_stock_sma_crossover  | -0.1664           | 0.3269                | -0.1237      | -0.4321      | 0.2848   |
| single_stock_breakout       | -0.0698           | 0.1320                | -0.2208      | -0.1517      | 0.0582   |


Observations:

- The RSI-based mean reversion variation yields the highest Sharpe and lowest drawdown among tested NVDA-only rules.
- Some trend-following single-stock rules underperform in this specific sample period, showing the risk of relying on one signal and one asset.

## 7) Deliverable 4: Portfolio Backtesting

This section evaluates portfolio construction over the full Nasdaq-100 pool.

### 7.1 Uniform weighting

For selected set S_t, each selected stock has:

- w_{i,t} = 1/N_t, if i \in S_t
- w_{i,t} = 0, if i \notin S_t

### 7.2 Risk-adjusted weighting (inverse volatility)

For selected set S_t, rolling volatility \hat{\sigma}_{i,t} is estimated from trailing returns (20-day default), then:

- raw weight: \tilde{w}*{i,t} = 1/\hat{\sigma}*{i,t}
- normalized: w_{i,t}=\tilde{w}*{i,t}/\sum*{j\in S_t}\tilde{w}_{j,t}

Edge-case handling implemented:

- If volatility is zero or missing, that asset is excluded from inverse-vol computation.
- If all selected assets have invalid volatility, the system falls back to equal weighting on S_t.

Portfolio comparison results:


| strategy                             | cumulative_return | annualized_volatility | sharpe_ratio | max_drawdown | win_rate |
| ------------------------------------ | ----------------- | --------------------- | ------------ | ------------ | -------- |
| benchmark_topk_momentum_equal_weight | 1.2576            | 0.2791                | 1.6701       | -0.2881      | 0.5260   |
| topk_momentum_inverse_vol            | 0.9178            | 0.2473                | 1.5043       | -0.2539      | 0.5177   |


Observation:

- Risk-adjusted weighting reduces volatility and drawdown, while equal-weight top-K momentum produces higher return and higher Sharpe in this sample.

## 8) Deliverable 5: Two New Strategies Beating Benchmark Strategies

Benchmarks:

- Benchmark 1: `benchmark_sma_cross_equal_weight` (SMA20 > SMA50 selection, equal weight)
- Benchmark 2: `benchmark_topk_momentum_equal_weight` (30-day top-K momentum, equal weight)

New strategies developed:

- `new_momentum_trend_inverse_vol`: 100-day momentum ranking + trend filter (SMA20 > SMA100) + inverse-vol weighting
- `new_residual_momentum_inverse_vol`: residual momentum score (long-horizon momentum penalized by short-horizon reversal) + inverse-vol weighting

Comparison (evaluation metric focus: Sharpe ratio):


| strategy                             | cumulative_return | annualized_volatility | sharpe_ratio | max_drawdown | win_rate |
| ------------------------------------ | ----------------- | --------------------- | ------------ | ------------ | -------- |
| new_momentum_trend_inverse_vol       | 1.9459            | 0.2902                | 2.0973       | -0.3320      | 0.4699   |
| new_residual_momentum_inverse_vol    | 1.3608            | 0.2525                | 1.9107       | -0.2436      | 0.4990   |
| benchmark_topk_momentum_equal_weight | 1.2576            | 0.2791                | 1.6701       | -0.2881      | 0.5260   |
| benchmark_sma_cross_equal_weight     | 0.2929            | 0.1673                | 0.8887       | -0.1812      | 0.4990   |


Conclusion:

- Both new strategies beat both benchmark strategies in Sharpe ratio:
  - 2.0973 > 1.6701 > 0.8887
  - 1.9107 > 1.6701 > 0.8887

