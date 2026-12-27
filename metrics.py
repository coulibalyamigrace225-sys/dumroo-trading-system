"""Mesures du backtest, comparaison à SPY et test sans chaque facteur."""

import math

import pandas as pd

from backtest import run_backtest
from config import (
    BACKTEST_START, COMMISSION_RATE, COST_STRESS_MULTIPLIER, DEV_END,
    INITIAL_CAPITAL, MONTHLY_TARGET, RESULTS_DIR, SLIPPAGE_RATE,
)
from factors import calculate_factors, load_data


def buy_and_hold(spy, start, end):
    """Achète SPY au premier jour, le garde, le vend à la dernière clôture."""
    days = spy.loc[start:end]
    buy_price = days["Open"].iloc[0] * (1 + SLIPPAGE_RATE)
    shares = math.floor(INITIAL_CAPITAL / (buy_price * (1 + COMMISSION_RATE)))
    cash = INITIAL_CAPITAL - shares * buy_price * (1 + COMMISSION_RATE)
    equity = cash + shares * days["Close"]
    equity.iloc[-1] = cash + shares * days["Close"].iloc[-1] * (
        1 - SLIPPAGE_RATE) * (1 - COMMISSION_RATE)
    return equity


def period_returns(equity, frequency):
    """Rendement de chaque mois ("M") ou de chaque année ("Y")."""
    last_values = equity.groupby(equity.index.to_period(frequency)).last()
    previous = last_values.shift(1).fillna(INITIAL_CAPITAL)
    return last_values / previous - 1


def summarize(equity, trades=None):
    """Résume une courbe de capital et, si fournis, ses trades."""
    years = (equity.index[-1] - equity.index[0]).days / 365.25
    total = equity.iloc[-1] / INITIAL_CAPITAL - 1
    peak = equity.cummax().clip(lower=INITIAL_CAPITAL)
    monthly = period_returns(equity, "M")
    result = {
        "rendement_total_%": 100 * total,
        "rendement_annuel_%": 100 * ((1 + total) ** (1 / years) - 1),
        "pire_drawdown_%": 100 * (equity / peak - 1).min(),
        "mois_objectif_atteint_%": 100 * (monthly >= MONTHLY_TARGET).mean(),
    }
    if trades is not None:
        result["nombre_trades"] = len(trades)
        result["taux_reussite_%"] = (
            100 * (trades["pnl"] > 0).mean() if len(trades) else 0.0)
    return result


def evaluate(spy, factors, start, end, prefix):
    """Compare la stratégie, les frais doublés, SPY et les variantes."""
    equity, trades = run_backtest(spy, factors, start, end)
    stressed, stressed_trades = run_backtest(
        spy, factors, start, end, COST_STRESS_MULTIPLIER)
    rows = {
        "Strategie (5 facteurs)": summarize(equity["equity"], trades),
        "Strategie, frais doubles": summarize(stressed["equity"], stressed_trades),
        "Achat-conservation SPY": summarize(buy_and_hold(spy, start, end)),
    }

    # Retirer un facteur : on le remplace par la moyenne des quatre autres,
    # ce qui donne exactement le score moyen à quatre facteurs.
    for name in factors.columns:
        variant = factors.copy()
        variant[name] = factors.drop(columns=name).mean(axis=1, skipna=False)
        v_equity, v_trades = run_backtest(spy, variant, start, end)
        rows[f"Sans {name}"] = summarize(v_equity["equity"], v_trades)

    table = pd.DataFrame(rows).T.round(2)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(RESULTS_DIR / f"{prefix}_summary.csv", index_label="scenario")
    for frequency, label in (("M", "monthly"), ("Y", "yearly")):
        returns = period_returns(equity["equity"], frequency)
        pd.DataFrame({
            "rendement_%": (100 * returns).round(2),
            "objectif_mensuel_atteint": returns >= MONTHLY_TARGET,
        } if frequency == "M" else {
            "rendement_%": (100 * returns).round(2),
        }).to_csv(RESULTS_DIR / f"{prefix}_{label}.csv", index_label="periode")
    return table


def main():
    """Période de développement uniquement."""
    spy, vix = load_data()
    factors = calculate_factors(spy, vix)
    table = evaluate(spy, factors, BACKTEST_START, DEV_END, "dev")
    print(table.to_string())


if __name__ == "__main__":
    main()
