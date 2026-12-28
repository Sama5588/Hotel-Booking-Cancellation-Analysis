import re

import streamlit as st

from src.donnees import RACINE

st.title("Recommandations et méthode")
texte = (RACINE / "outputs" / "reports" / "synthese.md").read_text(encoding="utf-8")
st.markdown(re.sub(r"\A# .*\n", "", texte))
