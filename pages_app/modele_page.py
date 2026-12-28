import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.interface import BLEU, ENCRE, GRIS, ORANGE, charger_modele, dec, ent, pct, style, tracer

_, i = charger_modele()
perf = pd.DataFrame(i["performances"])
lgbm = perf[perf["modele"] == "LightGBM optimisé"].iloc[0]; haut = perf.iloc[-1]
st.title("Performance du modèle")
st.markdown(f"LightGBM, réglé par Optuna sur les arrivées de 2015-2016, puis testé sur **{ent(i['n_test'])} réservations de 2017** qu'il n'avait jamais vues. "
            "Le tarif non remboursable, annulé à 99 %, est exclu : il n'a pas besoin d'un modèle et gonflerait le score.")
c = st.columns(4)
c[0].metric("ROC-AUC", dec(lgbm["auc"]), border=True, help="Probabilité que le modèle place une réservation annulée au-dessus d'une honorée. 0,50 = hasard.")
c[1].metric("Précision", pct(haut["precision"]), border=True, help="Parmi les réservations signalées, part réellement annulée")
c[2].metric("Rappel", pct(haut["rappel"]), border=True, help="Part des annulations que le modèle signale")
c[3].metric("F1-score", dec(haut["f1"]), border=True, help="Moyenne harmonique de la précision et du rappel")
st.caption("Précision, rappel et F1 au seuil opérationnel : on ne signale que les réservations les plus risquées.")

g, dr = st.columns(2, gap="large")
with g:
    st.subheader("Taux réel et prédit par niveau de risque")
    q = pd.DataFrame(i["groupes"]); fig = go.Figure()
    fig.add_bar(x=q["groupe"], y=q["observe"], name="Taux réel", marker_color=ORANGE, hovertemplate="Groupe %{x} : %{y:.1%}")
    fig.add_scatter(x=q["groupe"], y=q["predit"], name="Taux prédit", mode="markers", marker=dict(symbol="line-ew", size=24, line=dict(width=3, color=ENCRE), color=ENCRE), hovertemplate="Groupe %{x} : %{y:.1%}")
    fig.update_xaxes(dtick=1, range=[0.4, 10.6], title="Dix groupes égaux, du plus risqué (1) au moins risqué (10)")
    tracer(style(fig, 360, pourcent_y=True))
    st.markdown(f"Le modèle **trie bien** mais prédit trop peu d'annulations ({pct(i['predit_test'])} contre {pct(i['taux_test'])} en réalité). Il sert à prioriser, pas à prévoir l'occupation.")
with dr:
    st.subheader("Variables les plus utiles")
    imp = pd.Series(i["importance"]).sort_values(ascending=False).head(8)
    fig = go.Figure(go.Bar(x=imp.values, y=imp.index, orientation="h", marker_color=ORANGE, text=[dec(v, 3) for v in imp], textposition="outside", cliponaxis=False, hovertemplate="%{y} : %{text}<extra></extra>"))
    f = style(fig, 360, legende=False); f.update_xaxes(visible=False, range=[0, imp.max() * 1.2]); f.update_yaxes(autorange="reversed", showgrid=False); tracer(f)
    st.markdown("Baisse de l'AUC quand on mélange la variable. L'agence pèse lourd : le modèle est à réentraîner si les partenaires changent.")

g, dr = st.columns(2, gap="large")
with g:
    st.subheader("Courbe ROC")
    fig = go.Figure(); fig.add_scatter(x=[0, 1], y=[0, 1], mode="lines", line=dict(color=GRIS, width=1, dash="dash"), name="Hasard", hoverinfo="skip")
    fig.add_scatter(x=i["roc"]["fp"], y=i["roc"]["vp"], mode="lines", line=dict(color=ORANGE, width=2), name="LightGBM", hovertemplate="Rappel %{y:.0%} pour %{x:.0%} de fausses alertes<extra></extra>")
    f = style(fig, 340, pourcent_y=True, pourcent_x=True); f.update_xaxes(title="Réservations honorées signalées à tort"); f.update_yaxes(title="Annulations repérées"); tracer(f)
with dr:
    st.subheader("Comparaison")
    st.dataframe(pd.DataFrame({"Modèle": perf["modele"], "AUC": perf["auc"].map(lambda v: dec(v, 3)), "Précision": perf["precision"].map(pct), "Rappel": perf["rappel"].map(pct), "F1": perf["f1"].map(dec)}), hide_index=True, width="stretch")
    st.caption(f"Le seuil qui maximise le F1 signalerait {pct(i['part_signalee'], 0)} des réservations, ce qui est ingérable au quotidien. D'où le seuil opérationnel de la dernière ligne. Les deux premiers modèles signalent autant de réservations que LightGBM optimisé.")
    with st.expander("Pourquoi certains scores publiés sur ces données sont plus élevés", expanded=True):
        st.dataframe(pd.DataFrame({"Protocole": [p["protocole"] for p in i["protocoles"]], "AUC": [dec(p["auc"], 3) for p in i["protocoles"]]}), hide_index=True, width="stretch")
        st.markdown("Un découpage au hasard mélange passé et futur et place des lignes identiques des deux côtés. Le score retenu est plus bas, mais plus proche de ce qu'un hôtel obtiendrait.")
