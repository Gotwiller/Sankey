import streamlit as st
from streamlit_extras.colored_header import colored_header
from streamlit_extras.metric_cards import style_metric_cards
import pandas as pd
from datetime import datetime

# --- Configuration de la page ---
st.set_page_config(
    layout="wide",
    page_title="Analytics Dashboard",
    page_icon="📊"
)

# --- Ajouter un logo (optionnel) ---
# add_logo("https://via.placeholder.com/150")  # Remplace par ton logo

# --- En-tête personnalisé ---
colored_header(
    label="🏠 Home of Analytics",
#    description="Welcome to the dashboard where you can analyse your application's usage!",
    color_name="blue-70",
)

# --- Section de bienvenue ---
col1, col2 = st.columns([3, 1])
with col1:
    st.markdown(
        """
        <div style="background-color: #f8f9fa; padding: 15px; border-radius: 10px; border-left: 4px solid #4e73df;">
            <h4 style="margin-top: 0;">Welcome to 3DEXCITE dashboard !</h4>
            <p>Here, you can explore user behaviour through various interactive visualizations. 
            Use the <strong>sidebar</strong> to navigate between sections.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

df = pd.read_csv("data/xH/final_dataset.csv")
last_timestamp = df['timestamp'].max()
date = datetime.fromtimestamp(last_timestamp/1000)
date_formatee = date.strftime("%B %d %Y")

with col2:
    st.markdown(
        f"""
        <div style="text-align: center; background-color: #e9ecef; padding: 10px; border-radius: 10px; height: 100%;">
            <div style="font-size: 24px; margin-bottom: 5px;">📈</div>
            <small>Last data update :<br>{date_formatee}</small>
        </div>
        """,
        unsafe_allow_html=True
    )

# --- Section "Comment utiliser ce dashboard" (pliable) ---
#stoggle(
#    "How to use this dashboard ?",
 #   """
  #  - **🔍 Filtres** : Utilise les options de filtrage pour affiner tes analyses.
  #  """
#)

# --- Section "Analyses disponibles" ---
st.subheader("📂 Visualizations availaible")
col1, col2 = st.columns(2)

with col1:
    st.markdown(
        """
        <div style="background-color: #fff; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); height: 100%;">
            <div style="font-size: 24px; text-align: center; margin-bottom: 10px;">🔀</div>
            <h5 style="text-align: center; margin-bottom: 10px;">Sankey</h5>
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
            <div style="font-size: 24px; text-align: center; margin-bottom: 10px;">⏱️</div>
            <h5 style="text-align: center; margin-bottom: 10px;">Activity</h5>
            <p style="text-align: center; font-size: 14px; color: #6c757d;">
                Analyze <strong>temporal activity</strong>.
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
