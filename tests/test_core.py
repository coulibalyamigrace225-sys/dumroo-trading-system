"""Tests essentiels, sur des données artificielles."""

import numpy as np
import pandas as pd

from backtest import position_size, run_backtest
from decision import FACTOR_NAMES, decide
from factors import calculate_factors

FLAT = (100, 101, 99, 100)  # ouverture, haut, bas, clôture


def random_market(days=400):
    rng = np.random.default_rng(1)
    index = pd.bdate_range("2010-01-04", periods=days)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.01, days)))
    spy = pd.DataFrame({"Open": close * (1 + rng.normal(0, 0.003, days)),
                        "High": close * 1.01, "Low": close * 0.99,
                        "Close": close}, index=index)
    vix = pd.DataFrame({"Close": 15 + 5 * rng.random(days)}, index=index)
    return spy, vix


def scenario(rows, signals, cost_multiplier=1):
    """Backtest sur des prix et des signaux choisis (+1 achat, -1 vente)."""
    index = pd.bdate_range("2010-01-04", periods=20 + len(rows))
    spy = pd.DataFrame([FLAT] * 20 + rows, index=index,
                       columns=["Open", "High", "Low", "Close"])
    factors = pd.DataFrame(0.0, index=index, columns=list(FACTOR_NAMES))
    for day, value in signals.items():
        factors.iloc[20 + day] = value
    return run_backtest(spy, factors, index[20], index[-1], cost_multiplier)


def test_no_future_data():
    spy, vix = random_market()
    past = calculate_factors(spy.iloc[:300], vix.iloc[:300])
    full = calculate_factors(spy, vix).iloc[:300]
    pd.testing.assert_frame_equal(past, full)


def test_thresholds():
    scores = lambda value: pd.Series(value, index=list(FACTOR_NAMES))
    assert decide(scores(0.20), False)[0] == "BUY"
    assert decide(scores(0.19), False)[0] == "STAY OUT"
    assert decide(scores(-0.10), True)[0] == "SELL"
    assert decide(scores(np.nan), False)[0] == "STAY OUT"


def test_order_executes_next_day():
    _, trades = scenario([FLAT] * 4, {0: 1, 2: -1})
    dates = pd.bdate_range("2010-01-04", periods=24)
    assert trades["entry_date"].iloc[0] == dates[21]
    assert trades["exit_date"].iloc[0] == dates[23]


def test_costs_reduce_capital():
    normal, _ = scenario([FLAT] * 4, {0: 1, 2: -1})
    doubled, _ = scenario([FLAT] * 4, {0: 1, 2: -1}, cost_multiplier=2)
    assert doubled["equity"].iloc[-1] < normal["equity"].iloc[-1] < 100_000


def test_position_size_respects_risk_and_cash():
    shares = position_size(100_000, 100_000, 100, 95, 0.0001, 0.0002)
    assert 0 < shares * 5 <= 1_000
    tight = position_size(100_000, 100_000, 100, 99.9, 0.0001, 0.0002)
    assert tight * 100 <= 100_000


def test_stop_loss_is_near_one_percent():
    _, trades = scenario([FLAT, (100, 101, 90, 92), FLAT], {0: 1})
    assert -1_000 <= trades["pnl"].iloc[0] < -950


def test_circuit_breaker_stops_trading():
    rows = [FLAT, FLAT, (40, 41, 39, 40), FLAT, FLAT, FLAT]
    equity, trades = scenario(rows, {day: 1 for day in range(6)})
    assert len(trades) == 1
    assert equity["shares"].iloc[2:].sum() == 0
