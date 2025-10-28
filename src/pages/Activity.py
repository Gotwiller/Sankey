import pandas as pd
import plotly.express as px
import streamlit as st

# --- Charger les données ---
df = pd.read_csv("data/xH/final_dataset.csv")

# --- Conversion du timestamp en datetime ---
df['datetime'] = pd.to_datetime(df['timestamp'], unit='ms')

# --- Extraire jour de la semaine ---
df['weekday'] = df['datetime'].dt.dayofweek
jours_ordre = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
jours_map = dict(zip(range(7), jours_ordre))
df['weekday'] = df['weekday'].map(jours_map)

# --- Extraire l'heure ---
df['heure'] = df['datetime'].dt.hour

# --- Définir les plages horaires ---
def get_plage_horaire(h):
    if h >= 19 or h < 7:
        return '19h-07h (Night)'
    elif 7 <= h < 13:
        return '07h-13h (Morning)'
    else:
        return '13h-19h (Afternoon)'

df['plage_horaire'] = df['heure'].apply(get_plage_horaire)

# --- Interface utilisateur ---
st.title("Temporal analysis of user activity")
use_unique = st.checkbox("Display unique users insted of number of events")

# --- Calcul selon l'option choisie ---
if use_unique:
        heatmap_data = df.groupby(['weekday', 'plage_horaire'])['user.hash'].nunique().reset_index(name='count')
        titre = "Heatmap des utilisateurs uniques par jour et plage horaire"
else:
    heatmap_data = df.groupby(['weekday', 'plage_horaire']).size().reset_index(name='count')
    titre = "Events Heatmap by day and time slot"

# --- Transformer en matrice ---
heatmap_matrix = heatmap_data.pivot(index='plage_horaire', columns='weekday', values='count')

# --- Ordonner colonnes et lignes ---
plage_ordre = ['19h-07h (Night)', '07h-13h (Morning)', '13h-19h (Afternoon)']
heatmap_matrix = heatmap_matrix.reindex(columns=jours_ordre, index=plage_ordre)

# --- Créer la heatmap Plotly ---
fig = px.imshow(
    heatmap_matrix,
    text_auto=True,
    title=titre,
    aspect="auto",
    labels=dict(color="Number", x="Weekday", y="Time Slot")
)

# --- Afficher ---
st.plotly_chart(fig, use_container_width=True)
