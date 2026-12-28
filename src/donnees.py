"""Chargement et préparation des réservations."""
from pathlib import Path

import numpy as np
import pandas as pd

RACINE = Path(__file__).resolve().parents[1]
BRUT = RACINE / "data" / "raw" / "hotel_bookings.csv"

HOTELS = {"City Hotel": "Hôtel de ville", "Resort Hotel": "Complexe de vacances"}
ACOMPTES = {"No Deposit": "Sans acompte", "Non Refund": "Non remboursable", "Refundable": "Remboursable"}
SEGMENTS = {
    "Online TA": "Agences en ligne", "Offline TA/TO": "Agences et voyagistes", "Groups": "Groupes",
    "Direct": "Direct", "Corporate": "Entreprises",
}
CLIENTS = {
    "Transient": "Individuel", "Transient-Party": "Individuel lié à d'autres",
    "Contract": "Contrat", "Group": "Groupe",
}
DELAIS = ["0-7 j", "8-30 j", "31-90 j", "91-180 j", "181-365 j", "> 1 an"]
PREAVIS = ["> 90 j", "31-90 j", "8-30 j", "1-7 j", "Absence ou jour même"]
TARIF_MAX = 1000  # un seul tarif au-dessus : 5 400, dix fois le suivant (510)


def charger_brut(chemin=BRUT) -> pd.DataFrame:
    return pd.read_csv(chemin)


def preparer(brut: pd.DataFrame) -> pd.DataFrame:
    """Ajoute les variables d'analyse. Aucune ligne n'est supprimée.

    - `doublon` vaut True pour une ligne identique à une ligne précédente. Sans numéro de
      réservation, impossible de trancher entre vrai doublon et chambres d'un même groupe.
    - les tarifs aberrants (négatif ou > TARIF_MAX) deviennent manquants, et comptent zéro en valeur.
    """
    d = brut.copy()
    d["doublon"] = brut.duplicated()
    d["annulee"] = d["is_canceled"].astype(bool)
    d["arrivee"] = pd.to_datetime(
        d["arrival_date_year"].astype(str) + "-" + d["arrival_date_month"] + "-"
        + d["arrival_date_day_of_month"].astype(str), format="%Y-%B-%d")
    d["mois"] = d["arrivee"].dt.to_period("M").dt.to_timestamp()
    d["nuits"] = d["stays_in_weekend_nights"] + d["stays_in_week_nights"]
    d["enfants"] = d["children"].fillna(0) + d["babies"]
    d["tarif"] = d["adr"].where(d["adr"].between(0, TARIF_MAX))
    d["valeur"] = (d["tarif"] * d["nuits"]).fillna(0)
    d["hotel_fr"] = d["hotel"].map(HOTELS)
    d["acompte"] = d["deposit_type"].map(ACOMPTES)
    d["segment"] = d["market_segment"].map(SEGMENTS).fillna("Autres")
    d["client"] = d["customer_type"].map(CLIENTS)
    d["delai"] = pd.cut(d["lead_time"], [-1, 7, 30, 90, 180, 365, np.inf], labels=DELAIS)
    d["demandes"] = d["total_of_special_requests"].clip(upper=3).map(
        {0: "Aucune", 1: "Une", 2: "Deux", 3: "Trois ou plus"})
    jours = (d["arrivee"] - pd.to_datetime(d["reservation_status_date"])).dt.days
    d["preavis_jours"] = jours.where(d["annulee"])
    d["preavis"] = pd.cut(d["preavis_jours"], [-np.inf, 0, 7, 30, 90, np.inf], labels=PREAVIS[::-1])
    return d


def taux_par(d: pd.DataFrame, cles) -> pd.DataFrame:
    """Taux d'annulation et effectif par groupe."""
    return (d.groupby(cles, observed=True)
             .agg(reservations=("annulee", "size"), annulees=("annulee", "sum"), taux=("annulee", "mean"))
             .reset_index())
