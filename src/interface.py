"""Éléments partagés par les pages : données en cache, filtres, graphiques."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src import modele
from src.donnees import RACINE

ORANGE, BLEU, GRIS, ENCRE = "#d97757", "#2a78b8", "#a39a8c", "#2b2620"
COULEURS = {"Hôtel de ville": ORANGE, "Complexe de vacances": BLEU}
INS = "\u202f"  # espace fine insécable


def pct(x, d=1):
    return "–" if pd.isna(x) else f"{100 * x:.{d}f}".replace(".", ",") + INS + "%"


def ent(x):
    return "–" if pd.isna(x) else f"{x:,.0f}".replace(",", INS)


def euros(x):
    return f"{x / 1e6:.2f}".replace(".", ",") + INS + "M€" if abs(x) >= 1e6 else ent(x) + INS + "€"


def dec(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


@st.cache_data(show_spinner="Chargement des réservations…")
def reservations():
    return pd.read_parquet(RACINE / "data" / "processed" / "reservations.parquet")


@st.cache_data
def test_2017():
    return pd.read_parquet(RACINE / "data" / "processed" / "test_2017.parquet")


@st.cache_resource
def charger_modele():
    return modele.charger()


def filtres() -> pd.DataFrame:
    """Filtres de la barre latérale, conservés d'une page à l'autre."""
    d = reservations()
    etat = st.session_state.setdefault("filtres", {"hotel": "Les deux", "annee": "Toutes", "uniques": False})
    for k, v in etat.items():  # Streamlit oublie les contrôles d'une page quittée : on les réaligne
        st.session_state[f"_{k}"] = v

    def noter(k):
        st.session_state["filtres"][k] = st.session_state[f"_{k}"]

    with st.sidebar:
        st.subheader("Filtres")
        st.selectbox("Hôtel", ["Les deux", *COULEURS], key="_hotel", on_change=noter, args=("hotel",))
        st.selectbox("Année d'arrivée", ["Toutes", "2015", "2016", "2017"], key="_annee", on_change=noter, args=("annee",),
                     help="2015 commence en juillet, 2017 s'arrête en août")
        st.toggle("Retirer les lignes identiques", key="_uniques", on_change=noter, args=("uniques",),
                  help="31 994 lignes répètent exactement une autre ligne. Le fichier n'a pas de numéro "
                       "de réservation : doublons ou chambres d'un même groupe, on ne peut pas trancher.")
    if etat["hotel"] != "Les deux":
        d = d[d["hotel_fr"] == etat["hotel"]]
    if etat["annee"] != "Toutes":
        d = d[d["mois"].dt.year == int(etat["annee"])]
    return d[~d["doublon"]] if etat["uniques"] else d


def style(fig, hauteur=320, pourcent_y=False, pourcent_x=False, legende=True):
    fig.update_layout(height=hauteur, margin=dict(l=8, r=8, t=30 if legende else 8, b=8), separators=", ",
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(size=13, color=ENCRE),
                      showlegend=legende, legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0),
                      hoverlabel=dict(bgcolor="white", font_color=ENCRE), bargap=0.3, barcornerradius=4)
    fig.update_xaxes(gridcolor="#ece6db", zeroline=False, showgrid=False, automargin=True)
    fig.update_yaxes(gridcolor="#ece6db", zeroline=False, automargin=True)
    if pourcent_x:
        fig.update_xaxes(tickformat=".0%")
    if pourcent_y:
        fig.update_yaxes(tickformat=".0%")
    return fig


def tracer(fig, cle=None):
    st.plotly_chart(fig, width="stretch", key=cle, config={"displayModeBar": False})


def barres(t: pd.DataFrame, cat: str, hauteur=None, val="taux"):
    """Barres horizontales : taux et effectif écrits au bout."""
    fig = go.Figure(go.Bar(
        x=t[val], y=t[cat].astype(str), orientation="h", marker_color=ORANGE,
        text=[f"{pct(v)}  ({ent(n)})" for v, n in zip(t[val], t["reservations"])], textposition="outside",
        cliponaxis=False, hovertemplate="%{y} : %{text}<extra></extra>"))
    style(fig, hauteur or 60 + 42 * len(t), legende=False)
    fig.update_xaxes(visible=False, range=[0, max(0.01, t[val].max()) * 1.55])
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return fig


def tableau(df, titre="Voir les chiffres"):
    with st.expander(titre):
        st.dataframe(df, hide_index=True, width="stretch")
