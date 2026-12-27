
# ==========================================
# DUMROO TRADING SYSTEM
# Téléchargement des données historiques
# ==========================================

import yfinance as yf
import pandas as pd

from config import (
    TICKER,
    VIX_TICKER,
    START_DATE,
    END_DATE,
    DATA_DIR
)


def download_one(ticker, filename):
    """Télécharge les données historiques d'un actif."""

    print(f"Téléchargement de {ticker}...")

    data = yf.download(
        ticker,
        start=START_DATE,
        end=END_DATE,
        auto_adjust=False,
        progress=False,
        threads=False
    )

    # Vérifier que des données ont été reçues
    if data.empty:
        raise ValueError(f"Aucune donnée reçue pour {ticker}.")

    # Gérer les colonnes à plusieurs niveaux
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    # Nommer l'index des dates
    data.index.name = "Date"

    # Enregistrer les données dans un fichier CSV
    filepath = DATA_DIR / filename
    data.to_csv(filepath)

    print(f"Données enregistrées : {filepath}")
    print(f"Nombre de lignes : {len(data)}")


def main():
    # Créer le dossier data s'il n'existe pas
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Télécharger le SPY
    download_one(TICKER, "spy.csv")

    # Télécharger le VIX
    download_one(VIX_TICKER, "vix.csv")

    print("\nTéléchargement terminé avec succès !")


if __name__ == "__main__":
    main()
