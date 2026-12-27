"""Lance les évaluations. Le test final exige l'option --final."""

import sys

from config import (
    BACKTEST_START, DEV_END, RESULTS_DIR, TEST_END, TEST_START,
    VALIDATION_END, VALIDATION_START,
)
from backtest import run_backtest
from factors import calculate_factors, load_data
from metrics import evaluate


def run_period(spy, factors, start, end, prefix, title):
    print(f"\n=== {title} : {start} -> {end} ===")
    print(evaluate(spy, factors, start, end, prefix).to_string())
    equity, trades = run_backtest(spy, factors, start, end)
    equity.to_csv(RESULTS_DIR / f"{prefix}_equity.csv")
    trades.to_csv(RESULTS_DIR / f"{prefix}_trades.csv", index=False)


def main():
    spy, vix = load_data()
    factors = calculate_factors(spy, vix)

    if "--final" in sys.argv:
        if (RESULTS_DIR / "test_summary.csv").exists():
            print("Test final déjà exécuté : voir results/test_summary.csv")
            return
        run_period(spy, factors, TEST_START, TEST_END, "test", "TEST FINAL")
    else:
        run_period(spy, factors, BACKTEST_START, DEV_END, "dev", "Développement")
        run_period(spy, factors, VALIDATION_START, VALIDATION_END,
                   "validation", "Validation")


if __name__ == "__main__":
    main()
