"""Simulation économique de la reconfirmation ciblée."""
import pandas as pd


def simuler(test: pd.DataFrame, part: float, succes: float, revente: float,
            cout: float, dissuasion: float, tri: str = "risque") -> dict:
    """Effet estimé si l'on traite la fraction `part` des réservations.

    succes      part des annulations traitées qui sont évitées
    revente     part des chambres annulées qui auraient été revendues de toute façon
    cout        coût de traitement par réservation
    dissuasion  part des réservations honorées que la démarche ferait perdre
    tri         "risque" (score du modèle) ou "hasard" (même budget, sans modèle)
    """
    n = round(len(test) * part)
    if tri == "risque":
        s = test.nlargest(n, "risque", keep="first")
        annulees, val_ann = s["annulee"].sum(), s.loc[s["annulee"], "valeur"].sum()
        val_hon = s.loc[~s["annulee"], "valeur"].sum()
    else:
        annulees = test["annulee"].sum() * part
        val_ann = test.loc[test["annulee"], "valeur"].sum() * part
        val_hon = test.loc[~test["annulee"], "valeur"].sum() * part
    total_ann, total = test["annulee"].sum(), len(test)
    honorees_perdues = (n - annulees) * dissuasion
    evitees = annulees * succes
    brut = val_ann * succes
    gain = brut * (1 - revente)
    frais, perte = n * cout, val_hon * dissuasion
    marge = val_ann * (1 - revente)
    return {
        "traitees": n, "annulees_ciblees": annulees, "couverture": annulees / total_ann,
        "precision": annulees / n if n else 0.0, "evitees": evitees, "honorees_perdues": honorees_perdues,
        "conservees_net": evitees - honorees_perdues, "valeur_brute": brut, "gain_apres_revente": gain,
        "frais": frais, "perte_dissuasion": perte, "net": gain - frais - perte,
        "taux_avant": total_ann / total, "taux_apres": (total_ann - evitees + honorees_perdues) / total,
        "revenu_honore": test.loc[~test["annulee"], "valeur"].sum(),
        "seuil_rentabilite": (frais + perte) / marge if marge else None,
    }


SCENARIOS = {
    "Prudent": dict(part=0.20, succes=0.05, revente=0.70, cout=3.0, dissuasion=0.02),
    "Central": dict(part=0.20, succes=0.10, revente=0.50, cout=2.0, dissuasion=0.01),
    "Optimiste": dict(part=0.20, succes=0.20, revente=0.30, cout=1.0, dissuasion=0.005),
}
