"""Calcul des cinq facteurs de décision."""

import numpy as np
import pandas as pd

from config import DATA_DIR, RESULTS_DIR

PRICE_COLUMNS = ["Open", "High", "Low", "Close", "Adj Close"]

# Jours fériés boursiers pour lesquels le fichier VIX contient quand même une ligne
VIX_ONLY_HOLIDAYS = pd.to_datetime(["2026-05-25", "2026-09-07", "2026-11-26"])


def limiter(score):
    """Limite un score entre -1 et +1."""
    return score.clip(lower=-1, upper=1)


def read_prices(filename):
    """Lit un CSV, trie les dates et refuse les doublons."""
    data = pd.read_csv(DATA_DIR / filename, index_col="Date", parse_dates=True)
    if data.index.has_duplicates:
        raise ValueError(f"Dates en double dans {filename}.")
    return data.sort_index()


def load_data():
    """Charge SPY (prix ajustés) et le VIX, après contrôle."""
    spy = read_prices("spy.csv")
    vix = read_prices("vix.csv")

    # Un prix SPY absent ou négatif arrête le programme
    prices = spy[PRICE_COLUMNS]
    if prices.isna().any().any() or (prices <= 0).any().any():
        raise ValueError("Prix SPY manquant ou invalide.")

    # Une date VIX sans SPY doit être un jour férié connu
    unknown = vix.index.difference(spy.index).difference(VIX_ONLY_HOLIDAYS)
    if len(unknown) > 0:
        raise ValueError(f"Séances SPY manquantes : {list(unknown.date)}")

    # Ajuster tous les prix des dividendes avec le même coefficient
    ratio = spy["Adj Close"] / spy["Close"]
    for column in ["Open", "High", "Low", "Close"]:
        spy[column] = spy[column] * ratio

    return spy, vix


def calculate_factors(spy, vix):
    """Calcule les cinq facteurs avec les seules données passées."""
    close = spy["Close"]

    # F1 : tendance sur 200 jours
    sma200 = close.rolling(200).mean()
    f1 = limiter((close / sma200 - 1) / 0.05)

    # F2 : momentum sur 126 jours (environ six mois)
    f2 = limiter((close / close.shift(126) - 1) / 0.10)

    # F3 : repli à court terme
    sma20 = close.rolling(20).mean()
    std20 = close.rolling(20).std()
    f3 = limiter(-((close - sma20) / std20) / 2)
    f3 = f3.mask(np.isclose(std20, 0, atol=1e-12), 0.0)
    # Sous la SMA200, F3 ne peut pas être positif
    f3 = f3.mask(close < sma200, f3.clip(upper=0))

    # F4 : VIX aligné par date, sans remplissage
    vix_close = vix["Close"].reindex(spy.index)
    # Moyenne des 50 dernières valeurs disponibles
    vix_sma50 = vix_close.dropna().rolling(50).mean().reindex(spy.index)
    f4 = limiter((1 - vix_close / vix_sma50) / 0.20)

    # F5 : conviction en séance
    daily_return = np.log(close / spy["Open"])
    sum20 = daily_return.rolling(20).sum()
    std_return20 = daily_return.rolling(20).std()
    f5 = limiter(sum20 / (std_return20 * np.sqrt(20)) / 2)
    f5 = f5.mask(np.isclose(std_return20, 0, atol=1e-12), 0.0)

    return pd.DataFrame(
        {
            "F1_Tendance": f1,
            "F2_Momentum": f2,
            "F3_Repli": f3,
            "F4_VIX": f4,
            "F5_Conviction": f5,
        },
        index=spy.index,
    )


def main():
    spy, vix = load_data()
    factors = calculate_factors(spy, vix)

    # Retirer seulement la période de chauffe du début.
    # Les trous ultérieurs restent visibles.
    first_valid = factors.dropna().index[0]
    factors = factors.loc[first_valid:]

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    output_file = RESULTS_DIR / "factors.csv"
    factors.to_csv(output_file, index_label="Date")

    print(f"Nombre de lignes : {len(factors)}")
    print(f"Première date : {factors.index[0].date()}")
    print(f"Valeurs manquantes : {int(factors.isna().sum().sum())}")
    print(factors.tail())


if __name__ == "__main__":
    main()