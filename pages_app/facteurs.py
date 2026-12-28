import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.donnees import DELAIS, taux_par
from src.interface import COULEURS, barres, charger_modele, dec, filtres, pct, style, tableau, tracer

d = filtres()
_, infos = charger_modele()
st.title("Facteurs associés aux annulations")

st.subheader("Cinq hypothèses confrontées aux données")
h = pd.DataFrame(infos["hypotheses"])
st.table(pd.DataFrame({
    "": h["hypothese"], "Hypothèse": h["enonce"], "Verdict": h["verdict"], "Ce que l'on observe": h["conclusion"],
    "Effet": [f"{dec(e)} ({f})" for e, f in zip(h["effet"], h["force"])],
    "Effet sans lignes identiques": [f"{dec(e)} ({f})" for e, f in zip(h["effet_uniques"], h["force_uniques"])],
}).set_index(""))
st.caption("Effet : V de Cramér (variables à catégories) ou corrélation de rang (délai, tarif), de 0 à 1. Tous les tests donnent "
           "p < 0,001, ce qui est attendu avec 119 390 lignes : c'est la taille de l'effet qui compte. Ce tableau ne suit pas les filtres.")

st.subheader("Explorer un facteur")
choix = {"Délai de réservation": "delai", "Tarif par nuit": "tranche_tarif", "Demandes spéciales": "demandes",
         "Type de client": "client", "Segment de marché": "segment", "Client déjà venu": "deja_venu"}
nom = st.segmented_control("Facteur", list(choix), default="Délai de réservation", label_visibility="collapsed") or "Délai de réservation"
v = choix[nom]
tarifs = ["≤ 50", "50-75", "75-100", "100-125", "125-150", "150-200", "> 200"]
d = d.assign(tranche_tarif=pd.cut(d["tarif"], [-1, 50, 75, 100, 125, 150, 200, 1000], labels=tarifs),
             deja_venu=d["is_repeated_guest"].map({0: "Non", 1: "Oui"}))
ordre = {"delai": DELAIS, "tranche_tarif": tarifs, "demandes": ["Aucune", "Une", "Deux", "Trois ou plus"], "deja_venu": ["Non", "Oui"]}
t = taux_par(d, [v, "hotel_fr"])
rang = ordre.get(v) or taux_par(d, v).sort_values("taux", ascending=False)[v].tolist()
fig = go.Figure()
for hotel, col in COULEURS.items():
    x = t[t["hotel_fr"] == hotel].set_index(v).reindex(rang)
    if x["taux"].notna().any():
        fig.add_bar(x=rang, y=x["taux"], name=hotel, marker_color=col, text=[pct(q, 0) if pd.notna(q) else "" for q in x["taux"]], textposition="outside",
                    cliponaxis=False, customdata=x["reservations"], hovertemplate="%{x} : %{y:.1%} sur %{customdata:,} réservations<extra>" + hotel + "</extra>")
fig.update_xaxes(type="category"); fig.update_yaxes(rangemode="tozero")
tracer(style(fig, 380, pourcent_y=True))
LECTURE = {
    "delai": "Le taux monte à chaque palier de délai, dans les deux hôtels. C'est le signal le plus régulier du fichier.",
    "tranche_tarif": "La hausse avec le tarif se voit au complexe de vacances. En ville, il n'y a pas de tendance claire.",
    "demandes": "Un client qui précise ses attentes annule moins. Cela ne prouve pas qu'en susciter une le retiendrait : c'est à tester.",
    "client": "Les réservations individuelles isolées sont les plus souvent annulées. La catégorie Groupe compte peu de cas.",
    "segment": "Le taux élevé des groupes vient en grande partie du tarif non remboursable, étudié à la page suivante.",
    "deja_venu": "Les clients déjà venus annulent nettement moins, mais ils ne représentent que 3 % des réservations.",
}
st.info(LECTURE[v], icon=":material/lightbulb:")
tableau(t.assign(taux=t["taux"].map(pct)).rename(columns={v: nom, "hotel_fr": "Hôtel", "reservations": "Réservations", "annulees": "Annulées", "taux": "Taux"}))
st.caption("Ces écarts sont des associations : ils disent où regarder, pas ce qui cause l'annulation.")
