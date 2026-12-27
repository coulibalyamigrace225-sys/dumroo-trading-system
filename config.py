"""Configuration du projet Dumroo Trading System."""

from pathlib import Path

# Dossiers
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RESULTS_DIR = BASE_DIR / "results"

# Actifs
TICKER = "SPY"
VIX_TICKER = "^VIX"

# Téléchargement (la date de fin est exclue par yfinance)
START_DATE = "2006-01-01"
END_DATE = "2026-12-27"

# Périodes du backtest
BACKTEST_START = "2007-01-01"
DEV_END = "2018-12-31"
VALIDATION_START = "2019-01-01"
VALIDATION_END = "2022-12-31"
TEST_START = "2023-01-01"
TEST_END = "2026-12-24"

# Décision
BUY_THRESHOLD = 0.20
SELL_THRESHOLD = -0.10

# Risque
INITIAL_CAPITAL = 100_000
RISK_PER_TRADE = 0.01
ATR_PERIOD = 14
ATR_MULTIPLIER = 2.5
MAX_DRAWDOWN = 0.10
MONTHLY_TARGET = 0.005

# Coûts, par ordre
COMMISSION_RATE = 0.0001
SLIPPAGE_RATE = 0.0002
COST_STRESS_MULTIPLIER = 2