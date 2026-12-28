"""Variables, entraînement et usage du modèle d'annulation."""
import json
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
DOSSIER = RACINE / "modeles"
GRAINE = 42

# Seules les informations connues au moment de la réservation sont utilisées. Écartées : statut final,
# chambre attribuée, modifications, liste d'attente, parking et pays (renseignés ou corrigés plus tard).
NUMERIQUES = {
    "lead_time": "Délai de réservation", "tarif": "Tarif par nuit",
    "stays_in_week_nights": "Nuits en semaine", "stays_in_weekend_nights": "Nuits de week-end",
    "adults": "Adultes", "enfants": "Enfants", "is_repeated_guest": "Client déjà venu",
    "previous_cancellations": "Annulations passées",
    "previous_bookings_not_canceled": "Séjours passés honorés",
    "total_of_special_requests": "Demandes spéciales",
    "mois_arrivee": "Mois d'arrivée", "jour_arrivee": "Jour d'arrivée",
}
CATEGORIES = {
    "hotel": "Hôtel", "meal": "Formule repas", "market_segment": "Segment",
    "distribution_channel": "Canal", "reserved_room_type": "Type de chambre",
    "customer_type": "Type de client", "deposit_type": "Acompte", "agence": "Agence",
}
LIBELLES = NUMERIQUES | CATEGORIES
COLONNES = list(LIBELLES)


def apprendre_modalites(d: pd.DataFrame, nb_agences=40) -> dict:
    """Modalités vues à l'entraînement ; les petites agences sont regroupées dans « Autre »."""
    agences = d["agent"].dropna().astype(int).value_counts().index[:nb_agences]
    m = {c: sorted(d[c].dropna().unique().tolist()) for c in CATEGORIES if c != "agence"}
    m["agence"] = ["Aucune", "Autre"] + [str(a) for a in agences]
    return m


def matrice(d: pd.DataFrame, modalites: dict) -> pd.DataFrame:
    x = d.copy()
    arrivee = pd.to_datetime(x["arrivee"])
    x["mois_arrivee"], x["jour_arrivee"] = arrivee.dt.month, arrivee.dt.dayofweek
    a = pd.to_numeric(x["agent"], errors="coerce")
    code = a.map(lambda v: "Aucune" if pd.isna(v) else str(int(v)))
    x["agence"] = code.where(code.isin(modalites["agence"]), "Autre")
    for c in CATEGORIES:
        x[c] = pd.Categorical(x[c], categories=modalites[c])
    for c in NUMERIQUES:
        x[c] = pd.to_numeric(x[c]).astype(float)
    return x[COLONNES]


def entrainer(X, y, params: dict, arbres: int) -> lgb.Booster:
    p = {"objective": "binary", "verbosity": -1, "seed": GRAINE, "deterministic": True,
         "force_row_wise": True, "num_threads": 2, **params}
    return lgb.train(p, lgb.Dataset(X, y, categorical_feature=list(CATEGORIES), free_raw_data=False), arbres)


def sauver(modele: lgb.Booster, infos: dict):
    DOSSIER.mkdir(exist_ok=True)
    modele.save_model(str(DOSSIER / "modele_lightgbm.txt"))
    (DOSSIER / "modele_infos.json").write_text(json.dumps(infos, ensure_ascii=False, indent=2), encoding="utf-8")


def charger():
    modele = lgb.Booster(model_file=str(DOSSIER / "modele_lightgbm.txt"))
    return modele, json.loads((DOSSIER / "modele_infos.json").read_text(encoding="utf-8"))


def contributions(modele, X) -> pd.DataFrame:
    """Contribution de chaque variable au score (log-cotes, valeurs SHAP de LightGBM)."""
    return pd.DataFrame(modele.predict(X, pred_contrib=True)[:, :-1], columns=COLONNES, index=X.index)
