"""Backtest long-only : signal à la clôture, exécution à l'ouverture suivante."""

import math

import pandas as pd

from config import (
    ATR_MULTIPLIER, ATR_PERIOD, BACKTEST_START, COMMISSION_RATE, DEV_END,
    INITIAL_CAPITAL, MAX_DRAWDOWN, MONTHLY_TARGET, RESULTS_DIR,
    RISK_PER_TRADE, SLIPPAGE_RATE,
)
from decision import decide
from factors import calculate_factors, load_data


def average_true_range(spy):
    """ATR : amplitude vraie moyenne sur ATR_PERIOD jours."""
    previous_close = spy["Close"].shift(1)
    ranges = pd.concat(
        [
            spy["High"] - spy["Low"],
            (spy["High"] - previous_close).abs(),
            (spy["Low"] - previous_close).abs(),
        ],
        axis=1,
    )
    return ranges.max(axis=1).rolling(ATR_PERIOD).mean()


def position_size(equity, cash, buy_price, stop, commission, slippage):
    """Nombre d'actions : risque de 1 % au maximum, sans levier."""
    exit_price = stop * (1 - slippage)
    loss_per_share = (buy_price - exit_price) + commission * (buy_price + exit_price)
    by_risk = RISK_PER_TRADE * equity / loss_per_share
    by_cash = cash / (buy_price * (1 + commission))
    return max(0, math.floor(min(by_risk, by_cash)))


def run_backtest(spy, factors, start, end, cost_multiplier=1):
    """Simule la stratégie jour par jour. Retourne (capital quotidien, trades)."""
    commission = COMMISSION_RATE * cost_multiplier
    slippage = SLIPPAGE_RATE * cost_multiplier
    atr = average_true_range(spy)

    cash = peak = month_start_equity = last_equity = float(INITIAL_CAPITAL)
    position = None      # trade ouvert
    order = None         # ordre décidé la veille
    halted = False       # coupe-circuit déclenché
    month = target_month = None
    history, trades = [], []

    def close_position(date, raw_price, why):
        nonlocal cash, position
        price = raw_price * (1 - slippage)
        proceeds = position["shares"] * price * (1 - commission)
        cash += proceeds
        pnl = proceeds - position.pop("cost")
        trades.append({**position, "exit_date": date, "exit_price": price,
                       "exit_cause": why, "pnl": pnl})
        position = None

    dates = spy.loc[start:end].index
    for date in dates:
        day = spy.loc[date]
        current_month = (date.year, date.month)
        if current_month != month:
            month, month_start_equity = current_month, last_equity

        # 1. À l'ouverture : exécuter l'ordre de la veille
        if order and order["action"] == "SELL" and position:
            close_position(date, day["Open"], order["why"])
        elif order and order["action"] == "BUY" and target_month != current_month:
            buy_price = day["Open"] * (1 + slippage)
            stop = buy_price - ATR_MULTIPLIER * order["atr"]
            shares = position_size(cash, cash, buy_price, stop, commission, slippage)
            if shares > 0:
                cost = shares * buy_price * (1 + commission)
                cash -= cost
                position = {"entry_date": date, "entry_price": buy_price,
                            "shares": shares, "stop": stop, "cost": cost,
                            "entry_reason": order["why"]}
        order = None

        # 2. En séance : stop (gap à l'ouverture ou plus bas du jour)
        if position and day["Open"] <= position["stop"]:
            close_position(date, day["Open"], "Stop : ouverture sous le stop")
        elif position and day["Low"] <= position["stop"]:
            close_position(date, position["stop"], "Stop touché en séance")

        # 3. À la clôture : valoriser le portefeuille
        equity = cash + (position["shares"] * day["Close"] if position else 0)
        peak = max(peak, equity)
        drawdown = equity / peak - 1
        if equity / month_start_equity - 1 >= MONTHLY_TARGET:
            target_month = current_month

        # 4. Décider pour le lendemain
        decision, score, reason = decide(factors.loc[date], position is not None)
        if not halted and drawdown <= -MAX_DRAWDOWN:
            halted = True
            reason = "Coupe-circuit : drawdown maximal atteint."
            decision = "SELL" if position else "STAY OUT"
        elif halted:
            reason = "Système arrêté par le coupe-circuit."
            decision = "SELL" if position else "STAY OUT"
        if decision in ("BUY", "SELL"):
            order = {"action": decision, "why": reason, "atr": atr.loc[date]}

        history.append({"date": date, "equity": equity, "drawdown": drawdown,
                        "shares": position["shares"] if position else 0,
                        "decision": decision, "score": score, "reason": reason})
        last_equity = equity

    # Fin de période : solder la position à la dernière clôture
    if position:
        close_position(dates[-1], spy.loc[dates[-1], "Close"], "Fin de période")
        history[-1].update(equity=cash, drawdown=cash / peak - 1, shares=0)

    return pd.DataFrame(history).set_index("date"), pd.DataFrame(trades)


def main():
    """Lance uniquement la période de développement. Le test final reste caché."""
    spy, vix = load_data()
    factors = calculate_factors(spy, vix)
    equity, trades = run_backtest(spy, factors, BACKTEST_START, DEV_END)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    equity.to_csv(RESULTS_DIR / "dev_equity.csv")
    trades.to_csv(RESULTS_DIR / "dev_trades.csv", index=False)

    print(f"Période : {equity.index[0].date()} -> {equity.index[-1].date()}")
    print(f"Capital final : {equity['equity'].iloc[-1]:,.2f} USD")
    print(f"Pire drawdown : {equity['drawdown'].min():.2%}")
    print(f"Nombre de trades : {len(trades)}")


if __name__ == "__main__":
    main()
