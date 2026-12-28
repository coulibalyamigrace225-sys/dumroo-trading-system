"""Construit BACKTEST_REPORT.md à partir des fichiers de results/."""

import pandas as pd

from config import BASE_DIR, INITIAL_CAPITAL, MONTHLY_TARGET, RESULTS_DIR

PERIODS = {
    "dev": "Development (2007-2018)",
    "validation": "Validation (2019-2022)",
    "test": "Held-out test (2023-2026)",
}

SCENARIOS = {
    "Strategie (5 facteurs)": "Strategy (5 factors)",
    "Strategie, frais doubles": "Strategy, doubled costs",
    "Achat-conservation SPY": "SPY buy-and-hold",
    "Sans F1_Tendance": "Without F1 trend",
    "Sans F2_Momentum": "Without F2 momentum",
    "Sans F3_Repli": "Without F3 pullback",
    "Sans F4_VIX": "Without F4 VIX",
    "Sans F5_Conviction": "Without F5 session conviction",
}


def load(name, **options):
    return pd.read_csv(RESULTS_DIR / f"{name}.csv", **options)


def section(prefix, title):
    summary = load(f"{prefix}_summary", index_col="scenario")
    equity = load(f"{prefix}_equity", index_col="date", parse_dates=True)
    trades = load(f"{prefix}_trades", parse_dates=["entry_date"])
    monthly = load(f"{prefix}_monthly")

    lines = [f"## {title}", "",
             "| Scenario | Total return % | Annual % | Max drawdown % "
             "| Months at target % | Trades | Win rate % |",
             "|---|---|---|---|---|---|---|"]
    for name, row in summary.iterrows():
        cells = [
            f"{row['rendement_total_%']:.2f}",
            f"{row['rendement_annuel_%']:.2f}",
            f"{row['pire_drawdown_%']:.2f}",
            f"{row['mois_objectif_atteint_%']:.1f}",
            "-" if pd.isna(row["nombre_trades"]) else f"{row['nombre_trades']:.0f}",
            "-" if pd.isna(row["taux_reussite_%"]) else f"{row['taux_reussite_%']:.1f}",
        ]
        lines.append(f"| {SCENARIOS.get(name, name)} | " + " | ".join(cells) + " |")

    # Profit par année, en dollars et en pourcentage
    year_end = equity["equity"].groupby(equity.index.year).last()
    previous = year_end.shift(1).fillna(INITIAL_CAPITAL)
    lines += ["", "**Profit by year**", "", "| Year | Profit USD | Return % |",
              "|---|---|---|"]
    for year, value in year_end.items():
        profit = value - previous[year]
        lines.append(f"| {year} | {profit:,.0f} | {100 * profit / previous[year]:.2f} |")

    # Résultats comparés aux objectifs et aux limites
    reached = int((monthly["rendement_%"] >= 100 * MONTHLY_TARGET).sum())
    worst_loss = 0.0
    for _, trade in trades.iterrows():
        before = equity.loc[equity.index < trade["entry_date"], "equity"]
        capital = before.iloc[-1] if len(before) else INITIAL_CAPITAL
        worst_loss = min(worst_loss, trade["pnl"] / capital)
    halted = equity["reason"].astype(str).str.contains("Coupe-circuit").any()

    lines += [
        "", "**Against targets and limits**", "",
        f"- Monthly target (+0.5%): reached in {reached} of {len(monthly)} months.",
        f"- Largest loss on one trade: {100 * worst_loss:.2f}% of capital "
        "(budget: 1%).",
        f"- Largest drawdown at daily close: "
        f"{summary.loc['Strategie (5 facteurs)', 'pire_drawdown_%']:.2f}% "
        "(limit: 10%).",
        f"- Circuit breaker triggered: {'yes' if halted else 'no'}.", "",
    ]
    return "\n".join(lines)


def main():
    intro = (
        "# Backtest report\n\n"
        f"SPY daily, long-only, starting capital USD {INITIAL_CAPITAL:,}. "
        "Orders execute at the next open. Commission 0.01% and slippage 0.02% "
        "per order. Each period starts with fresh capital; an open position is "
        "closed at the end of the period. Monthly results are in "
        "`results/*_monthly.csv`, every trade and its reason (in French) in "
        "`results/*_trades.csv`.\n\n"
        "Factor removal rows replace one factor with the average of the other "
        "four. With so few trades, they are indications, not proof.\n\n"
    )
    body = "\n".join(section(p, t) for p, t in PERIODS.items())
    (BASE_DIR / "BACKTEST_REPORT.md").write_text(intro + body, encoding="utf-8")
    print("Rapport créé : BACKTEST_REPORT.md")


if __name__ == "__main__":
    main()
