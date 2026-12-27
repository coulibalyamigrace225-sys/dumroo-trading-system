"""Interface : affiche les résultats enregistrés, sans rien recalculer."""

import altair as alt
import pandas as pd
import streamlit as st

from config import RESULTS_DIR

PERIODS = {
    "Test final (2023-2026)": "test",
    "Validation (2019-2022)": "validation",
    "Développement (2007-2018)": "dev",
}


def load(name, **options):
    return pd.read_csv(RESULTS_DIR / f"{name}.csv", **options)


st.set_page_config(page_title="Dumroo Trading System", layout="wide")
st.title("Dumroo Trading System")
st.caption("SPY quotidien, cinq facteurs, achat uniquement. "
           "Données historiques, aucun argent réel.")

prefix = PERIODS[st.selectbox("Période", list(PERIODS))]

if not (RESULTS_DIR / f"{prefix}_equity.csv").exists():
    st.error("Résultats absents. Lancez d'abord run.py.")
    st.stop()

equity = load(f"{prefix}_equity", index_col="date", parse_dates=True)
summary = load(f"{prefix}_summary", index_col="scenario")
trades = load(f"{prefix}_trades")
strategy = summary.loc["Strategie (5 facteurs)"]

columns = st.columns(4)
columns[0].metric("Rendement total", f"{strategy['rendement_total_%']:.2f} %")
columns[1].metric("Pire drawdown", f"{strategy['pire_drawdown_%']:.2f} %")
columns[2].metric("Taux de réussite", f"{strategy['taux_reussite_%']:.0f} %")
columns[3].metric("Trades", f"{strategy['nombre_trades']:.0f}")

last = equity.iloc[-1]
st.subheader(f"Dernière décision au {equity.index[-1].date()} : {last['decision']}")
st.write(f"Score : {last['score']:+.3f}. {last['reason']}")
st.caption("HOLD : position ouverte conservée. En fin de période, le backtest "
           "solde toute position pour faire les comptes.")

st.subheader("Capital (USD)")
# Graphique fixe (sans zoom à la molette), axe centré sur les valeurs
chart = alt.Chart(equity.reset_index()).mark_line().encode(
    x=alt.X("date:T", title="Date"),
    y=alt.Y("equity:Q", title="USD", scale=alt.Scale(zero=False)),
)
st.altair_chart(chart)

st.subheader("Comparaison et contribution des facteurs")
st.dataframe(summary)

st.subheader("Rendement par année (%)")
st.dataframe(load(f"{prefix}_yearly"), hide_index=True)

with st.expander("Rendement par mois et objectif de 0,5 %"):
    st.dataframe(load(f"{prefix}_monthly"), hide_index=True)

st.subheader("Trades et leurs raisons")
st.dataframe(trades, hide_index=True)
