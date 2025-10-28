import streamlit as st

st.set_page_config(layout="wide")

st.title("Accueil")
st.write("Bienvenue sur le dashboard de l'application xHighlight !")
st.markdown("""
Utilisez la barre latérale pour naviguer entre les différentes analyses :
- 🔄 Sankey : Flux de navigation.
- ⏱️ Temporalité : Utilisation dans le temps.
""")