import datetime as dt

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import modele
from src.donnees import CLIENTS, HOTELS, SEGMENTS, TARIF_MAX
from src.interface import BLEU, ORANGE, charger_modele, ent, pct, style, tracer

mod, infos = charger_modele()
mo = infos["modalites"]


def niveau(p):
    return "Élevé" if p >= infos["seuil_haut"] else "Moyen" if p >= infos["seuil"] else "Faible"


st.title("Évaluer des réservations")
st.markdown("Le modèle estime le risque à partir de ce que l'hôtel sait au moment de la réservation. Appris sur deux hôtels portugais en 2015-2016, il est **une démonstration**, pas un outil prêt pour un autre établissement.")
une, lot = st.tabs(["Une réservation", "Un fichier CSV"])

with une:
    with st.form("resa"):
        a, b, c = st.columns(3)
        hotel = a.selectbox("Hôtel", list(HOTELS), format_func=HOTELS.get)
        arrivee = a.date_input("Date d'arrivée", dt.date(2017, 7, 14), format="DD/MM/YYYY")
        lead = a.number_input("Délai de réservation (jours)", 0, 737, 120)
        semaine = a.number_input("Nuits en semaine", 0, 50, 2)
        weekend = a.number_input("Nuits de week-end", 0, 19, 1)
        tarif = b.number_input("Tarif par nuit (€)", 0.0, float(TARIF_MAX), 100.0, step=5.0)
        segment = b.selectbox("Segment", list(SEGMENTS), format_func=SEGMENTS.get)
        client = b.selectbox("Type de client", list(CLIENTS), format_func=CLIENTS.get)
        agence = b.selectbox("Agence (code du fichier)", mo["agence"], index=mo["agence"].index("9") if "9" in mo["agence"] else 0, help="Le code 9 est l'agence la plus fréquente. « Aucune » pour une réservation sans intermédiaire.")
        repas = b.selectbox("Formule repas", ["BB", "HB", "FB", "SC"], format_func={"BB": "Petit-déjeuner", "HB": "Demi-pension", "FB": "Pension complète", "SC": "Sans repas"}.get)
        adultes = c.number_input("Adultes", 1, 10, 2)
        enfants = c.number_input("Enfants", 0, 10, 0)
        demandes = c.number_input("Demandes spéciales", 0, 5, 0)
        passees = c.number_input("Annulations passées du client", 0, 26, 0)
        honores = c.number_input("Séjours passés honorés", 0, 72, 0)
        st.form_submit_button("Estimer le risque", type="primary")
    ligne = pd.DataFrame([{
        "hotel": hotel, "arrivee": pd.Timestamp(arrivee), "lead_time": lead, "tarif": tarif, "stays_in_week_nights": semaine, "stays_in_weekend_nights": weekend,
        "adults": adultes, "enfants": enfants, "is_repeated_guest": int(honores > 0), "previous_cancellations": passees, "previous_bookings_not_canceled": honores,
        "total_of_special_requests": demandes, "meal": repas, "market_segment": segment, "distribution_channel": {"Direct": "Direct", "Corporate": "Corporate"}.get(segment, "TA/TO"),
        "reserved_room_type": "A", "customer_type": client, "deposit_type": "No Deposit", "agent": None if agence == "Aucune" else -1 if agence == "Autre" else int(agence)}])
    X = modele.matrice(ligne, mo); p = float(mod.predict(X)[0]); n = niveau(p)
    g, dr = st.columns([1, 2], gap="large")
    with g:
        st.metric("Risque d'annulation estimé", pct(p, 0), border=True)
        {"Élevé": st.error, "Moyen": st.warning, "Faible": st.success}[n](f"Risque **{n.lower()}**", icon={"Élevé": ":material/priority_high:", "Moyen": ":material/remove:", "Faible": ":material/check:"}[n])
        st.markdown({"Élevé": "À inclure dans la reconfirmation ciblée.", "Moyen": "Message de bienvenue et recueil des préférences.", "Faible": "Aucune démarche particulière."}[n])
        st.caption(f"Élevé : dès {pct(infos['seuil_haut'], 0)}. Moyen : dès {pct(infos['seuil'], 0)}. Réservation sans acompte, chambre de type A.")
    with dr:
        st.markdown("**Ce qui fait monter ou baisser ce risque**")
        s = modele.contributions(mod, X).iloc[0]; s = s[s.abs().sort_values(ascending=False).index].head(7)
        noms = [modele.LIBELLES[k] for k in s.index]
        fig = go.Figure(go.Bar(x=s.values, y=noms, orientation="h", marker_color=[ORANGE if v > 0 else BLEU for v in s], hovertemplate="%{y} : %{x:+.2f}<extra></extra>"))
        f = style(fig, 300, legende=False); f.update_yaxes(autorange="reversed", showgrid=False); f.update_xaxes(zeroline=True, zerolinecolor="#c9c2b5", title="← baisse le risque · augmente le risque →", showticklabels=False); tracer(f)

with lot:
    requises = ["hotel", "lead_time", "arrival_date_year", "arrival_date_month", "arrival_date_day_of_month", "stays_in_weekend_nights", "stays_in_week_nights", "adults", "children", "babies", "meal",
                "market_segment", "distribution_channel", "is_repeated_guest", "previous_cancellations", "previous_bookings_not_canceled", "reserved_room_type", "deposit_type", "agent", "customer_type", "adr", "total_of_special_requests"]
    exemple = pd.DataFrame([["City Hotel", 210, 2017, "July", 14, 1, 2, 2, 0, 0, "BB", "Online TA", "TA/TO", 0, 0, 0, "A", "No Deposit", 9, "Transient", 110.0, 0],
                            ["Resort Hotel", 5, 2017, "August", 3, 2, 3, 2, 1, 0, "HB", "Direct", "Direct", 1, 0, 2, "D", "No Deposit", None, "Transient", 145.0, 2]], columns=requises)
    st.markdown("Le fichier doit avoir les colonnes du jeu de données d'origine. Le statut d'annulation n'est pas nécessaire.")
    st.download_button("Télécharger un modèle de fichier", exemple.to_csv(index=False).encode("utf-8"), "modele_reservations.csv", "text/csv", icon=":material/download:")
    f = st.file_uploader("Fichier de réservations", type="csv")
    if f:
        try:
            r = pd.read_csv(f, sep=None, engine="python")
            manque = [k for k in requises if k not in r]
            if manque:
                st.error("Colonnes manquantes : " + ", ".join(manque)); st.stop()
            x = r.assign(arrivee=pd.to_datetime(r["arrival_date_year"].astype(str) + "-" + r["arrival_date_month"].astype(str) + "-" + r["arrival_date_day_of_month"].astype(str), format="%Y-%B-%d"),
                         enfants=r["children"].fillna(0) + r["babies"].fillna(0), tarif=r["adr"].where(r["adr"].between(0, TARIF_MAX)))
            r["risque"] = mod.predict(modele.matrice(x, mo)).round(3)
        except (ValueError, TypeError, pd.errors.ParserError) as e:
            st.error(f"Ce fichier n'a pas pu être lu : {e}"); st.stop()
        r["niveau"] = r["risque"].map(niveau)
        hors = r["deposit_type"] == "Non Refund"
        r.loc[hors, "niveau"] = "Hors modèle"; r.loc[hors, "risque"] = None
        r = r.sort_values("risque", ascending=False)
        c = st.columns(3)
        c[0].metric("Réservations", ent(len(r)), border=True); c[1].metric("Risque élevé", ent((r["niveau"] == "Élevé").sum()), border=True); c[2].metric("Hors modèle", ent(hors.sum()), border=True, help="Tarif non remboursable, exclu de l'apprentissage")
        st.dataframe(r[["risque", "niveau", "hotel", "lead_time", "arrival_date_year", "arrival_date_month", "arrival_date_day_of_month", "market_segment", "adr", "total_of_special_requests"]].head(1000), hide_index=True, width="stretch",
                     column_config={"risque": st.column_config.ProgressColumn("Risque", min_value=0, max_value=1, format="percent"), "niveau": "Niveau"})
        st.download_button("Télécharger le résultat", r.to_csv(index=False).encode("utf-8"), "reservations_evaluees.csv", "text/csv", type="primary", icon=":material/download:")
