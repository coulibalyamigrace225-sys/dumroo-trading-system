# Dumroo 5-Factor Trading Decision System

Daily, long-only decision system on SPY: **BUY** (open a position), **SELL** (close it), **STAY OUT** (hold cash). An open position that is kept is shown as HOLD. Historical data only, no real money.

## Setup (Windows PowerShell, Python 3.14)

```powershell
git clone https://github.com/coulibalyamigrace225-sys/dumroo-trading-system.git
cd dumroo-trading-system
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks the activation, run `Set-ExecutionPolicy -Scope Process RemoteSigned` and activate again.

## Use

```powershell
python run.py                  # development (2007-2018) and validation (2019-2022)
python run.py --final          # held-out test (2023-2026), runs only once
python make_report.py          # builds BACKTEST_REPORT.md from results/
python -m pytest -q            # automated tests (7 expected)
python -m streamlit run app.py # dashboard
```

The final test refuses to run again while `results/test_summary.csv` exists. To reproduce it, delete that file.

Data is frozen in `data/`. **Do not run `download_data.py`** unless you want to replace it: results would then differ.

## Files

| File | Role |
|---|---|
| `config.py` | Dates, thresholds, risk limits, costs |
| `factors.py` | Data checks and the five factors |
| `decision.py` | Average score, decision and reason |
| `backtest.py` | Execution, position size, stop, circuit breaker |
| `metrics.py` | Performance, buy-and-hold, factor removal tests |
| `run.py` | Runs the evaluations and saves `results/` |
| `make_report.py` | Writes the backtest report from saved results |
| `download_data.py` | Downloads SPY and VIX data |
| `app.py` | Dashboard (reads saved results only) |
| `tests/test_core.py` | Tests on artificial data |

## Rules

Each factor scores from -1 to +1; `limit(x) = max(-1, min(1, x))`. C = close, O = open.

| Factor | Formula | Why |
|---|---|---|
| F1 Trend | `limit((C/SMA200 - 1) / 0.05)` | Long-term direction |
| F2 Momentum | `limit((C/C[126 days ago] - 1) / 0.10)` | Strength over six months |
| F3 Pullback | `limit(-z/2)`, z = 20-day z-score; never positive below SMA200 | Avoid buying after a sharp rise |
| F4 VIX | `limit((1 - VIX/SMA50(VIX)) / 0.20)` | Change in market fear |
| F5 Session conviction (our variant) | `limit(Q/2)`, Q = sum20(r) / (std20(r)·√20), r = ln(C/O) | Price action without overnight gaps |

Score = equal-weight average. BUY if score ≥ 0.20 and flat; SELL if score ≤ -0.10 and in position.

**Execution:** decision at the close, order at the next open.

**Risk:** stop = entry - 2.5 × ATR14 (ATR known on the signal day); 1% of capital at risk per trade, no leverage; 10% drawdown circuit breaker; monthly target +0.5% (no new buy for the rest of the month once reached).

**Costs:** commission 0.01% and slippage 0.02% per order; also tested doubled.
