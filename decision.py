"""Transforme les cinq scores en une décision expliquée."""

import pandas as pd

from config import BUY_THRESHOLD, RESULTS_DIR, SELL_THRESHOLD

FACTOR_NAMES = {
    "F1_Tendance": "tendance",
    "F2_Momentum": "momentum",
    "F3_Repli": "repli",
    "F4_VIX": "VIX",
    "F5_Conviction": "conviction",
}


def explain(scores):
    """Liste les facteurs favorables et défavorables, du plus fort au plus faible."""
    ordered = scores.sort_values(key=abs, ascending=False)
    positive = [f"{FACTOR_NAMES[n]} {v:+.2f}" for n, v in ordered.items() if v > 0]
    negative = [f"{FACTOR_NAMES[n]} {v:+.2f}" for n, v in ordered.items() if v < 0]
    return (
        f"Favorables : {', '.join(positive) or 'aucun'}. "
        f"Défavorables : {', '.join(negative) or 'aucun'}."
    )


def decide(scores, in_position):
    """Retourne (décision, score moyen, raison) pour une journée.

    HOLD n'est pas un signal : la position ouverte est simplement conservée.
    """
    scores = scores[list(FACTOR_NAMES)].astype(float)
    waiting = "HOLD" if in_position else "STAY OUT"

    # Un facteur absent interdit tout achat ou vente fondé sur le score
    if scores.isna().any():
        return waiting, float("nan"), "Donnée manquante : aucun signal."

    # L'arrondi évite qu'un score de 0.20 soit lu comme 0.19999999999
    score = round(float(scores.mean()), 10)

    if not in_position and score >= BUY_THRESHOLD:
        decision = "BUY"
    elif in_position and score <= SELL_THRESHOLD:
        decision = "SELL"
    else:
        decision = waiting

    return decision, score, explain(scores)


def main():
    factors = pd.read_csv(RESULTS_DIR / "factors.csv", index_col="Date")
    date = factors.index[-1]

    print(f"Date du signal : {date}")
    for in_position in (False, True):
        decision, score, reason = decide(factors.loc[date], in_position)
        state = "en position" if in_position else "en liquidités"
        print(f"\nSi {state} : {decision} (score {score:+.3f})")
        print(reason)


if __name__ == "__main__":
    main()