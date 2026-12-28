import plotly.graph_objects as go
import streamlit as st

from src.donnees import PREAVIS, taux_par
from src.interface import COULEURS, barres, ent, euros, filtres, pct, style, tableau, tracer

d = filtres()
st.title("Annulations de réservations hôtelières")
ann = d[d["annulee"]]
tot = (ann["preavis_jours"] > 7).mean()
st.markdown(f"**{pct(d['annulee'].mean())}** des réservations sont annulées. **{pct(tot, 0)}** de ces annulations tombent "
            "plus d'une semaine avant l'arrivée : l'hôtel a alors du temps pour revendre la chambre.")

u = d[~d["doublon"]]
c = st.columns(4)
c[0].metric("Taux d'annulation", pct(d["annulee"].mean()), border=True, help=f"{ent(len(ann))} annulées sur {ent(len(d))} réservations, clients absents compris")
c[1].metric("Sans lignes répétées", pct(u["annulee"].mean()), border=True, help="Taux d'annulation si les lignes répétées sont des doublons")
c[2].metric("Valeur annulée", euros(ann["valeur"].sum()), border=True, help="Tarif × nuits. C'est un plafond : une chambre revendue n'est pas perdue. Euro supposé, le fichier ne précise pas la monnaie.")
c[3].metric("Dont à 7 j ou moins", euros(ann.loc[ann["preavis_jours"] <= 7, "valeur"].sum()), border=True, help="Valeur annulée 7 jours ou moins avant l'arrivée, clients absents compris : la part la plus difficile à revendre")

st.subheader("Taux d'annulation par mois d'arrivée")
t = taux_par(d, ["mois", "hotel_fr"])
fig = go.Figure()
for h, col in COULEURS.items():
    x = t[t["hotel_fr"] == h]
    if len(x):
        fig.add_scatter(x=x["mois"], y=x["taux"], name=h, mode="lines", line=dict(color=col, width=2),
                        customdata=x["reservations"], hovertemplate="%{y:.1%} sur %{customdata:,} réservations")
fig.update_layout(hovermode="x unified")
fig.update_xaxes(tickformat="%m/%Y", hoverformat="%m/%Y"); fig.update_yaxes(rangemode="tozero")
tracer(style(fig, 340, pourcent_y=True))

g, dr = st.columns(2)
with g:
    st.subheader("Combien de temps avant l'arrivée")
    p = ann["preavis"].value_counts().reindex(PREAVIS).rename("reservations").rename_axis("preavis").reset_index()
    p["taux"] = p["reservations"] / p["reservations"].sum()
    st.caption("Part des annulations, puis leur nombre")
    tracer(barres(p, "preavis"))
with dr:
    st.subheader("Selon le segment de marché")
    st.caption("Taux d'annulation, puis nombre de réservations")
    s = taux_par(d, "segment").sort_values("taux", ascending=False)
    tracer(barres(s, "segment"))
tableau(t.assign(mois=t["mois"].dt.strftime("%Y-%m"), taux=t["taux"].map(pct)).rename(columns={"mois": "Mois", "hotel_fr": "Hôtel", "reservations": "Réservations", "annulees": "Annulées", "taux": "Taux"}), "Voir les chiffres par mois")
