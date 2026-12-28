import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.donnees import taux_par
from src.interface import COULEURS, ORANGE, barres, ent, filtres, pct, style, tableau, tracer

d = filtres()
st.title("Acompte et saison")
st.subheader("Le tarif non remboursable est presque toujours annulé")
g, dr = st.columns([3, 2], gap="large")
with g:
    st.caption("Taux d'annulation, puis nombre de réservations")
    tracer(barres(taux_par(d, "acompte").sort_values("taux", ascending=False), "acompte", 210))
nr = d[d["acompte"] == "Non remboursable"]
with dr:
    st.markdown("**Ne pas en conclure que l'acompte fait annuler.** Ces réservations forment une population à part :")
    if len(nr):
        st.markdown(f"- **{pct(nr['segment'].isin(['Groupes', 'Agences et voyagistes']).mean(), 0)}** viennent de groupes ou d'agences hors ligne\n"
                    f"- **{pct(nr['doublon'].mean(), 0)}** sont des lignes identiques à une autre\n"
                    f"- leur délai médian est de **{ent(nr['lead_time'].median())} jours**, contre {ent(d.loc[d['acompte'] == 'Sans acompte', 'lead_time'].median())} sans acompte")
    st.markdown("Blocages de chambres par des agences ou façon particulière d'enregistrer ces dossiers ? Le fichier ne permet pas de trancher. À demander à l'hôtel avant de changer la politique d'acompte.")
st.markdown("**À segment égal, l'écart persiste**")
t = taux_par(d, ["segment", "acompte"]); t = t[t["reservations"] >= 30]
p = t.pivot(index="segment", columns="acompte", values="taux").map(pct); n = t.pivot(index="segment", columns="acompte", values="reservations")
p = p.where(n.notna(), "–")
st.dataframe(p.rename_axis("Segment").reset_index(), hide_index=True, width="stretch")
st.caption("Un tiret signale moins de 30 réservations")

st.subheader("Volume et taux d'annulation selon le mois")
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
x = d.assign(annee=d["mois"].dt.year, m=d["mois"].dt.month)
q = x.pivot_table(index="annee", columns="m", values="annulee", aggfunc="mean").reindex(columns=range(1, 13))
nb = x.pivot_table(index="annee", columns="m", values="annulee", aggfunc="size").reindex(columns=range(1, 13))
fig = go.Figure(go.Heatmap(z=q.values, x=MOIS, y=[str(a) for a in q.index], colorscale=[[0, "#fbf1ec"], [1, ORANGE]], showscale=False, xgap=3, ygap=3,
                           text=[["" if pd.isna(v) else pct(v, 0) for v in r] for r in q.values], texttemplate="%{text}", customdata=nb.values,
                           hovertemplate="%{x} %{y} : %{text} sur %{customdata:,} réservations<extra></extra>", hoverongaps=False))
fig.update_yaxes(autorange="reversed", type="category")
st.caption("Taux d'annulation par mois d'arrivée")
f = style(fig, 90 + 46 * len(q), legende=False); f.update_yaxes(showgrid=False); tracer(f)

v = taux_par(d, ["mois", "hotel_fr"]); fig = go.Figure()
for h, col in COULEURS.items():
    y = v[v["hotel_fr"] == h]
    if len(y):
        fig.add_scatter(x=y["mois"], y=y["reservations"], name=h, mode="lines", line=dict(color=col, width=2), hovertemplate="%{y:,} réservations")
fig.update_layout(hovermode="x unified"); fig.update_xaxes(tickformat="%m/%Y", hoverformat="%m/%Y"); fig.update_yaxes(rangemode="tozero")
st.caption("Nombre de réservations par mois d'arrivée")
tracer(style(fig, 300))
st.info("Chaque mois n'est observé que deux fois, et un même mois varie beaucoup d'une année à l'autre (novembre : 21 % en 2015, 37 % en 2016 pour les deux hôtels). "
        "On voit des variations, pas une saisonnalité établie.", icon=":material/info:")
