import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.interface import GRIS, ORANGE, ent, euros, pct, style, tableau, test_2017, tracer
from src.simulation import SCENARIOS, simuler

t = test_2017()
st.title("La reconfirmation ciblée")
st.markdown("**Proposition.** Le modèle note chaque réservation. Les plus risquées reçoivent un message qui recueille leurs préférences, puis une demande de reconfirmation "
            "30 jours avant l'arrivée, avec un petit avantage pour qui confirme. Les autres clients ne sont pas dérangés.")

CLES = ["part", "succes", "revente", "cout", "dissuasion"]


def appliquer():
    s = SCENARIOS.get(st.session_state["scenario"])
    if s:
        for k in CLES:
            st.session_state[k] = s[k] if k == "cout" else s[k] * 100


if "part" not in st.session_state:
    st.session_state["scenario"] = "Central"; appliquer()
st.subheader("Résultat sur les arrivées de janvier à août 2017")
haut = st.container()
g, dr = st.columns([1, 2], gap="large")
with g:
    st.subheader("Hypothèses")
    st.segmented_control("Scénario de départ", list(SCENARIOS), key="scenario", on_change=appliquer)
    st.slider("Réservations traitées (%)", 5.0, 100.0, step=5.0, key="part", format="%.0f %%")
    st.slider("Annulations évitées parmi elles (%)", 0.0, 50.0, step=1.0, key="succes", format="%.0f %%", help="Hypothèse : aucune donnée du fichier ne permet de l'estimer")
    st.slider("Chambres annulées revendues de toute façon (%)", 0.0, 100.0, step=5.0, key="revente", format="%.0f %%", help="Une chambre qui aurait été revendue ne rapporte rien de plus si l'annulation est évitée")
    st.slider("Coût par réservation traitée (€)", 0.0, 20.0, step=0.5, key="cout", format="%.1f €", help="Message, avantage offert, temps de réception")
    st.slider("Clients fiables perdus à cause de la démarche (%)", 0.0, 10.0, step=0.5, key="dissuasion", format="%.1f %%")
h = {k: st.session_state[k] if k == "cout" else st.session_state[k] / 100 for k in CLES}
r, a = simuler(t, **h), simuler(t, **h, tri="hasard")
with haut:
    c = st.columns(3)
    c[0].metric("Gain net estimé", euros(r["net"]), f"{pct(r['net'] / r['revenu_honore'])} du revenu honoré", border=True)
    c[1].metric("Annulations évitées", ent(r["evitees"]), f"{ent(r['honorees_perdues'])} séjours honorés perdus", delta_color="off", delta_arrow="off", border=True)
    c[2].metric("Taux d'annulation", pct(r["taux_apres"]), f"contre {pct(r['taux_avant'])} sans action", delta_color="off", delta_arrow="off", border=True)
with dr:
    st.subheader("Du revenu conservé au gain net")
    (st.error if r["net"] < 0 else st.success)(
        ("**Non rentable** avec ces hypothèses. " if r["net"] < 0 else "**Rentable** avec ces hypothèses. ")
        + (f"Il faut éviter au moins {pct(r['seuil_rentabilite'])} des annulations traitées pour rentrer dans ses frais." if r["seuil_rentabilite"] is not None and r["seuil_rentabilite"] <= 1 else "Aucun taux de réussite ne couvrirait les frais."),
        icon=":material/trending_down:" if r["net"] < 0 else ":material/trending_up:")
    etapes = [("Valeur<br>conservée", r["valeur_brute"]), ("Déjà revendue<br>sans action", r["gain_apres_revente"] - r["valeur_brute"]), ("Coût des<br>démarches", -r["frais"]), ("Clients fiables<br>perdus", -r["perte_dissuasion"])]
    fig = go.Figure(go.Waterfall(x=[e[0] for e in etapes] + ["Gain net"], y=[e[1] for e in etapes] + [0], measure=["relative"] * 4 + ["total"], text=[euros(e[1]) for e in etapes] + [euros(r["net"])], textposition="outside", cliponaxis=False,
                                 increasing_marker_color=ORANGE, decreasing_marker_color=GRIS, totals_marker_color="#2b2620", connector_line_color="#c9c2b5", hovertemplate="%{x} : %{text}<extra></extra>"))
    f = style(fig, 380, legende=False); f.update_yaxes(visible=False); f.update_xaxes(tickangle=0); tracer(f)

st.subheader("Ce que le modèle apporte")
st.markdown(f"Traiter {pct(h['part'], 0)} des réservations choisies par le modèle couvre **{pct(r['couverture'], 0)}** des annulations. Au hasard, le même effort en couvre {pct(a['couverture'], 0)} et rapporte {euros(a['net'])}.")
q = np.arange(0.05, 1.001, 0.05); autres = {k: v for k, v in h.items() if k != "part"}
S = pd.DataFrame([{"part": x, "Ciblage par le modèle": simuler(t, part=x, **autres)["net"], "Même effort, au hasard": simuler(t, part=x, **autres, tri="hasard")["net"]} for x in q])
fig = go.Figure()
for nom, col in [("Ciblage par le modèle", ORANGE), ("Même effort, au hasard", GRIS)]:
    fig.add_scatter(x=S["part"], y=S[nom], name=nom, mode="lines", line=dict(color=col, width=2), hovertemplate="%{y:,.0f} €")
fig.add_hline(y=0, line_color="#c9c2b5", line_width=1); fig.add_vline(x=h["part"], line_color="#2b2620", line_width=1, line_dash="dot")
f = style(fig, 340, pourcent_x=True); f.update_layout(hovermode="x unified"); f.update_xaxes(title="Part des réservations traitées"); f.update_yaxes(title="Gain net (€)", tickformat=",.0f"); tracer(f)

st.subheader("Les trois scénarios")
T = {n: simuler(t, **p) for n, p in SCENARIOS.items()}
st.dataframe(pd.DataFrame([{"Scénario": n, "Réussite": pct(p["succes"], 0), "Revente": pct(p["revente"], 0), "Coût": f"{p['cout']:.0f} €", "Clients perdus": pct(p["dissuasion"]), "Annulations évitées": ent(T[n]["evitees"]), "Gain net": euros(T[n]["net"])} for n, p in SCENARIOS.items()]), hide_index=True, width="stretch")
st.warning("Le ciblage est mesuré sur des données réelles. La réussite, la revente, le coût et la dissuasion sont **supposés**. Ces montants sont des estimations, pas une preuve d'efficacité : seul un test sur des clients tirés au sort peut l'établir.", icon=":material/warning:")
st.caption("Hors tarif non remboursable. Euro supposé : le fichier ne précise pas la monnaie.")
