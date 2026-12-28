"""Application Streamlit : annulations de réservations hôtelières.

Lancer : streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="Annulations hôtelières", page_icon=":material/hotel:", layout="wide")

pages = {
    "Comprendre": [
        st.Page("pages_app/accueil.py", title="Vue d'ensemble", icon=":material/dashboard:", default=True),
        st.Page("pages_app/facteurs.py", title="Facteurs et hypothèses", icon=":material/science:"),
        st.Page("pages_app/acompte_saison.py", title="Acompte et saison", icon=":material/calendar_month:"),
    ],
    "Anticiper": [
        st.Page("pages_app/modele_page.py", title="Performance du modèle", icon=":material/query_stats:"),
        st.Page("pages_app/prediction.py", title="Évaluer des réservations", icon=":material/person_search:"),
    ],
    "Agir": [
        st.Page("pages_app/simulation_page.py", title="Proposition et simulation", icon=":material/tune:"),
        st.Page("pages_app/methode.py", title="Recommandations et méthode", icon=":material/menu_book:"),
    ],
}
st.navigation(pages).run()
