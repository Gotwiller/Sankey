import streamlit as st
from streamlit_extras.colored_header import colored_header
from streamlit_extras.metric_cards import style_metric_cards
import pandas as pd
from datetime import datetime
import os
from dotenv import load_dotenv

# --- Configuration de la page ---
st.set_page_config(
    initial_sidebar_state="collapsed",
    layout="wide",
    page_title="3DEXCITE Analytics",
    page_icon="🏠"
)

st.markdown(
    """
    <script>
        window.addEventListener('load', function() {
            const sidebar = document.querySelector('[data-testid="stSidebar"]');
            if (sidebar) {
                sidebar.style.transition = 'margin-left 0.3s';
                sidebar.style.marginLeft = '-20rem';
            }
        });
    </script>
    """,
    unsafe_allow_html=True
)

# Gestion de la variable d'environnement nécessaire à bash pour executer le code
load_dotenv()
project_path = os.getenv("PROJECT_PATH")



st.markdown(
    """
<style>
    [data-testid="collapsedControl"] {
        display: none
    }
</style>
""",
    unsafe_allow_html=True,
)

# --- Ajouter un logo (optionnel) ---
# add_logo("https://via.placeholder.com/150")  # Remplace par ton logo

# --- En-tête personnalisé ---
colored_header(
    label="📊 3DEXCITE Analytics",
    color_name="blue-70",
)

# --- Section de bienvenue ---
col1, col2 = st.columns([3, 1])

with col1:
    st.markdown(
        """
        <div style="background-color: #f8f9fa; padding: 15px; border-radius: 10px; border-left: 4px solid #4e73df;">
            <p>On this app, you can explore user behaviour through various interactive visualizations. 
            Use the <strong>sidebar</strong> to navigate between 3DEXCITE applications.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

df = pd.read_csv(project_path +"/data/xH/final_dataset.csv")
last_timestamp = df['timestamp'].max()
date = datetime.fromtimestamp(last_timestamp/1000)
date_formatee = date.strftime("%B %d %Y")


with col2:
    st.markdown(
        f"""
        <div style="text-align: center; background-color: #e9ecef; padding: 10px; border-radius: 10px; height: 100%;">
            <div style="font-size: 24px; margin-bottom: 5px;">📆</div>
            <small>Last data update :<br>{date_formatee}</small>
        </div>
        """,
        unsafe_allow_html=True
    )

st.subheader("💻Applications Tracked")
col1, col2 = st.columns(2)

with col1:
    st.markdown(
        """
        <div style="background-color: #fff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); height: 100%;">
            <h5 style="text-align: center; margin-bottom: 10px;">xHighlight</h5>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        """
        <div style="background-color: #fff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); height: 100%;">
            <h5 style="text-align: center; margin-bottom: 10px;">3DStory</h5>
        </div>
        """,
        unsafe_allow_html=True
    )

# --- Section "Analyses disponibles" ---
st.subheader("📂Sections availaible for each application")
col1, col2 = st.columns(2)

with col1:
    st.markdown(
        """
        <div style="background-color: #fff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); height: 100%;">
            <div style="font-size: 24px; text-align: center; margin-bottom: 10px;">🔀</div>
            <h5 style="text-align: center; margin-bottom: 10px;">Sankey Tool</h5>
            <p style="text-align: center; font-size: 14px; color: #6c757d;">
                Visualize <strong>user's workflow</strong> and identify hot points.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        """
        <div style="background-color: #fff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); height: 100%;">
            <div style="font-size: 24px; text-align: center; margin-bottom: 10px;">📉</div>
            <h5 style="text-align: center; margin-bottom: 10px;">Dashboard</h5>
            <p style="text-align: center; font-size: 14px; color: #6c757d;">
                Have a <strong>global</strong> view of the app with multiple <strong>metrics</strong> and <strong>visualizations</strong>.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

# Appliquer un style aux cartes métriques
style_metric_cards(background_color="#f8f9fa", border_left_color="#4e73df")


# --- Pied de page ---
#st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; color: #6c757d; font-size: 12px;">
        <p>Analytics Dashboard • Version 1.0 • <a href="mailto:gautier.meyrieux@3ds.com" style="color: #6c757d;">Support</a></p>
    </div>
    """,
    unsafe_allow_html=True
)
