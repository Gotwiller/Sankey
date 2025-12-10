import streamlit as st
from streamlit_navigation_bar import st_navbar

def show_navbar():
    pages = ["Home", "Activity", "Sankey", "Test"]

    styles = {
        "nav": {
            "background-color": "rgb(123, 209, 146)",
            "padding": "10px",
        },
        "div": {
            "max-width": "32rem",
        },
        "span": {
            "border-radius": "0.5rem",
            "color": "rgb(49, 51, 63)",
            "margin": "0 0.125rem",
            "padding": "0.4375rem 0.625rem",
        },
        "active": {
            "background-color": "rgba(255, 255, 255, 0.25)",
        },
        "hover": {
            "background-color": "rgba(255, 255, 255, 0.35)",
        },
    }

    page = st_navbar(pages, styles=styles)

    # Optionnel : afficher un texte en haut selon la page sélectionnée
    if page == "Home":
        st.write("🏠 Home page")
    elif page == "Activity":
        st.write("📊 Activity page")
    elif page == "Sankey":
        st.write("🔗 Sankey page")
    elif page == "Test":
        st.write("🧪 Test page")

    return page
