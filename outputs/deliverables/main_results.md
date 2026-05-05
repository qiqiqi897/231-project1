# Main Results for Deliverables 3-5

## Deliverable 3: NVDA Single-Stock Strategy Evaluation


| strategy                    | cumulative_return | annualized_volatility | sharpe_ratio | max_drawdown | win_rate |
| --------------------------- | ----------------- | --------------------- | ------------ | ------------ | -------- |
| single_stock_rsi_reversion  | 0.4820            | 0.1906                | 1.1704       | -0.0736      | 0.0229   |
| single_stock_mean_reversion | 0.3172            | 0.3658                | 0.5753       | -0.2885      | 0.2370   |
| single_stock_momentum       | -0.0125           | 0.3272                | 0.1478       | -0.4121      | 0.3015   |
| single_stock_sma_crossover  | -0.1664           | 0.3269                | -0.1237      | -0.4321      | 0.2848   |
| single_stock_breakout       | -0.0698           | 0.1320                | -0.2208      | -0.1517      | 0.0582   |


## Deliverable 4: Portfolio Construction Comparison


| strategy                             | cumulative_return | annualized_volatility | sharpe_ratio | max_drawdown | win_rate |
| ------------------------------------ | ----------------- | --------------------- | ------------ | ------------ | -------- |
| benchmark_topk_momentum_equal_weight | 1.2576            | 0.2791                | 1.6701       | -0.2881      | 0.5260   |
| topk_momentum_inverse_vol            | 0.9178            | 0.2473                | 1.5043       | -0.2539      | 0.5177   |


## Deliverable 5: Benchmarks vs New Strategies


| strategy                             | cumulative_return | annualized_volatility | sharpe_ratio | max_drawdown | win_rate |
| ------------------------------------ | ----------------- | --------------------- | ------------ | ------------ | -------- |
| new_momentum_trend_inverse_vol       | 1.9459            | 0.2902                | 2.0973       | -0.3320      | 0.4699   |
| new_residual_momentum_inverse_vol    | 1.3608            | 0.2525                | 1.9107       | -0.2436      | 0.4990   |
| benchmark_topk_momentum_equal_weight | 1.2576            | 0.2791                | 1.6701       | -0.2881      | 0.5260   |
| benchmark_sma_cross_equal_weight     | 0.2929            | 0.1673                | 0.8887       | -0.1812      | 0.4990   |
