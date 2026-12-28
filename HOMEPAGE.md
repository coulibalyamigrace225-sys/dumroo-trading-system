# Dumroo 5-Factor Trading Decision System

**Objective:** decide each day whether to BUY, SELL or STAY OUT on SPY, explain why, control risk, and test this honestly on historical data. No real money.

## Five factors (equal weights, each from -1 to +1)

| Factor | Why we chose it |
|---|---|
| Trend (price vs 200-day average) | Follow the long-term direction |
| Momentum (126 days) | Measure the strength of the move |
| Pullback (20-day z-score, not positive below the 200-day average) | Avoid buying after a sharp rise |
| VIX vs its 50-day average | Detect rising fear |
| Session conviction (our variant: open-to-close returns) | See price action without overnight gaps |

**Decision:** buy if the average is at least +0.20; sell (close) if it is at most -0.10. Orders execute at the next open.

**Risk:** 2.5×ATR stop, 1% risk per trade, 10% circuit breaker, +0.5% monthly target, trading costs included.

## Verified results

| Period | Strategy return / max drawdown | SPY buy-and-hold | Trades | Win rate |
|---|---|---|---|---|
| Development 2007-2018 | +35.2% / -4.5% | +124.5% / -55.2% | 16 | 56% |
| Validation 2019-2022 | +7.1% / -6.5% | +66.0% / -33.7% | 8 | 38% |
| Held-out test 2023-2026 | +14.4% / -3.5% | +102.2% / -18.7% | 5 | 80% |

**We did not beat SPY on return.** Our drawdowns were much smaller, partly because we hold less market exposure.

## Limits
- Very few trades: 80% means 4 wins out of 5.
- Test return was 3.45% a year, below the ~6% implied by the monthly target.
- On the test, removing momentum improved return and removing pullback improved drawdown. Rules were kept frozen.
- The test period is not truly blind: recent market history is known.
- Price gaps can exceed stops. Cash earns 0%. Data comes from yfinance, with no second-source check.

## Left out, and why
Short selling (complexity), machine learning and weight optimisation (overfitting risk), live trading (not needed), multiple assets and news analysis (a small working system comes first).

## AI log
**Used for:** Claude for design, code, tests and documents; ChatGPT for planning, checking and understanding.

**Wrong, then fixed:** an early factor script used unadjusted prices and forward-filled VIX; a proposed VIX date check would have failed on market holidays; the first chart could be zoomed into a misleading view.

**Rejected:** short selling; we chose long-only.
