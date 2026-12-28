# Backtest report

SPY daily, long-only, starting capital USD 100,000. Orders execute at the next open. Commission 0.01% and slippage 0.02% per order. Each period starts with fresh capital; an open position is closed at the end of the period. Monthly results are in `results/*_monthly.csv`, every trade and its reason (in French) in `results/*_trades.csv`.

Factor removal rows replace one factor with the average of the other four. With so few trades, they are indications, not proof.

## Development (2007-2018)

| Scenario | Total return % | Annual % | Max drawdown % | Months at target % | Trades | Win rate % |
|---|---|---|---|---|---|---|
| Strategy (5 factors) | 35.17 | 2.54 | -4.50 | 34.7 | 16 | 56.2 |
| Strategy, doubled costs | 34.30 | 2.49 | -4.43 | 34.7 | 16 | 56.2 |
| SPY buy-and-hold | 124.52 | 6.98 | -55.16 | 59.7 | - | - |
| Without F1 trend | 19.70 | 1.51 | -6.97 | 29.2 | 28 | 46.4 |
| Without F2 momentum | 25.13 | 1.89 | -6.28 | 34.0 | 25 | 44.0 |
| Without F3 pullback | 29.03 | 2.15 | -5.91 | 36.1 | 40 | 45.0 |
| Without F4 VIX | 32.86 | 2.40 | -5.01 | 34.7 | 14 | 50.0 |
| Without F5 session conviction | 30.49 | 2.24 | -4.25 | 36.1 | 14 | 57.1 |

**Profit by year**

| Year | Profit USD | Return % |
|---|---|---|
| 2007 | -779 | -0.78 |
| 2008 | 0 | 0.00 |
| 2009 | 4,125 | 4.16 |
| 2010 | 2,114 | 2.05 |
| 2011 | -448 | -0.43 |
| 2012 | 3,253 | 3.10 |
| 2013 | 11,843 | 10.94 |
| 2014 | 2,847 | 2.37 |
| 2015 | -2,975 | -2.42 |
| 2016 | 2,243 | 1.87 |
| 2017 | 10,095 | 8.26 |
| 2018 | 2,852 | 2.16 |

**Against targets and limits**

- Monthly target (+0.5%): reached in 50 of 144 months.
- Largest loss on one trade: -1.00% of capital (budget: 1%).
- Largest drawdown at daily close: -4.50% (limit: 10%).
- Circuit breaker triggered: no.

## Validation (2019-2022)

| Scenario | Total return % | Annual % | Max drawdown % | Months at target % | Trades | Win rate % |
|---|---|---|---|---|---|---|
| Strategy (5 factors) | 7.07 | 1.73 | -6.51 | 41.7 | 8 | 37.5 |
| Strategy, doubled costs | 6.87 | 1.68 | -6.50 | 39.6 | 8 | 37.5 |
| SPY buy-and-hold | 65.95 | 13.53 | -33.67 | 62.5 | - | - |
| Without F1 trend | -4.91 | -1.25 | -9.28 | 27.1 | 17 | 23.5 |
| Without F2 momentum | 0.10 | 0.03 | -6.23 | 35.4 | 13 | 23.1 |
| Without F3 pullback | 5.47 | 1.34 | -4.74 | 43.8 | 13 | 38.5 |
| Without F4 VIX | 4.68 | 1.15 | -6.99 | 35.4 | 9 | 22.2 |
| Without F5 session conviction | 4.11 | 1.01 | -6.66 | 41.7 | 8 | 25.0 |

**Profit by year**

| Year | Profit USD | Return % |
|---|---|---|
| 2019 | 5,799 | 5.80 |
| 2020 | -117 | -0.11 |
| 2021 | 8,627 | 8.16 |
| 2022 | -7,234 | -6.33 |

**Against targets and limits**

- Monthly target (+0.5%): reached in 20 of 48 months.
- Largest loss on one trade: -0.99% of capital (budget: 1%).
- Largest drawdown at daily close: -6.51% (limit: 10%).
- Circuit breaker triggered: no.

## Held-out test (2023-2026)

| Scenario | Total return % | Annual % | Max drawdown % | Months at target % | Trades | Win rate % |
|---|---|---|---|---|---|---|
| Strategy (5 factors) | 14.42 | 3.45 | -3.48 | 41.7 | 5 | 80.0 |
| Strategy, doubled costs | 14.12 | 3.38 | -3.45 | 41.7 | 5 | 80.0 |
| SPY buy-and-hold | 102.23 | 19.40 | -18.73 | 58.3 | - | - |
| Without F1 trend | 8.58 | 2.09 | -4.99 | 39.6 | 10 | 60.0 |
| Without F2 momentum | 15.53 | 3.70 | -4.09 | 45.8 | 6 | 83.3 |
| Without F3 pullback | 14.19 | 3.40 | -2.90 | 39.6 | 8 | 75.0 |
| Without F4 VIX | 10.98 | 2.66 | -3.61 | 41.7 | 6 | 66.7 |
| Without F5 session conviction | 12.66 | 3.05 | -3.60 | 41.7 | 6 | 66.7 |

**Profit by year**

| Year | Profit USD | Return % |
|---|---|---|
| 2023 | 2,518 | 2.52 |
| 2024 | 7,763 | 7.57 |
| 2025 | 3,322 | 3.01 |
| 2026 | 818 | 0.72 |

**Against targets and limits**

- Monthly target (+0.5%): reached in 20 of 48 months.
- Largest loss on one trade: -0.99% of capital (budget: 1%).
- Largest drawdown at daily close: -3.48% (limit: 10%).
- Circuit breaker triggered: no.
