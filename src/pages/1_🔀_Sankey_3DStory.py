import streamlit as st
from datetime import date, datetime
import pandas as pd
from scripts import sankey_function as sf
from scripts.activity import matrix_function as mf
import os
from dotenv import load_dotenv


# Gestion de la variable d'environnement nécessaire à bash pour executer le code
load_dotenv()
project_path = os.getenv("PROJECT_PATH")

st.set_page_config(
    layout="wide",
    page_title="Sankey 3DStory",
    page_icon="🔀"
    )

# CSS pour masquer totalement la sidebar et réduire l'espace en haut
st.markdown(
    """
    <style>
        [data-testid="stSidebar"] {
            display: none !important;
        }
        /* Réduire l'espace en haut */
        .block-container {
                    padding-top: 3rem;
                    padding-bottom: 0rem;
                    padding-left: 5rem;
                    padding-right: 5rem;
                }
    </style>
    """,
    unsafe_allow_html=True,
)

#page = st.radio(
#    "Navigation :",
#    ["Sankey Tool", "Dashboard"],
#    horizontal=True,
#    label_visibility="collapsed"
#)

df = pd.read_csv(project_path + "/data/3DStory/final_dataset.csv")
### Préparation des options du dropdown
labels_df = pd.read_csv(project_path + "/data/3DStory/all_labels.csv")

dropdown_options = [
        label for label in labels_df["label"].dropna().unique()
]
dropdown_options.sort()
###Initialisation des paramètres


col1, col2 = st.columns([4,2])

with col1:
    col01, col02 = st.columns([2,2], vertical_alignment="center")
    with col01:
        st.header("Interactive Sankey Tool")
        #Mapping des options
        direction_mapping = {
            "End": 0,
            "Start": 1
        }
    with col02:
        show_params = st.checkbox("Display parameters", value=True)

### Affichage des paramètres

if show_params:
    with col1:
        col11, col12, col13, col14 = st.columns([3,3,2,2], vertical_alignment="center")

        # Gestion des dates 
        d_rs,  d_s = date(2025,1,1), date(2025,1,1)

        # Valeurs par défaut
        last_timestamp = df['timestamp'].max()
        last_date = datetime.fromtimestamp(last_timestamp/1000)
        d_re, d_e = date(last_date.year,last_date.month,last_date.day), date(last_date.year,last_date.month,last_date.day)

        # Date Range
        st.session_state.date_range= col11.date_input("Daterange", value=(d_s,d_e), min_value=d_rs, max_value=d_re, format="MM.DD.YYYY")
        # Select label
        st.session_state.selected_label = col12.selectbox("Command to target", options=dropdown_options, index=43)
        # Graph direction
        direction_option= col13.radio("Target Position", options=["Start", "End"], index=0, key="sankey_direction")
        st.session_state.direction = direction_mapping[direction_option]
        # Flows details
        st.session_state.flow_details = col14.checkbox("Flows details", value=False)

        st.session_state.user_range = st.slider("Top X% of users (ordered by number of events):", min_value=0.0, max_value=100.0, value=(0.0,100.0), step=0.1)

    with col2:   
        st.session_state.flux1 = st.slider("Number of outgoing flows from Stage 0:", min_value=1, max_value=10, value=4, step=1)
        st.session_state.flux2 = st.slider("Number of outgoing flows from Stage 1:", min_value=1, max_value=15, value=6, step=1)
        st.session_state.flux3 = st.slider("Number of outgoing flows from Stage 2:", min_value=1, max_value=20, value=8, step=1)

##Gestion des erreurs et affichage du graphique
if (len(st.session_state.date_range) != 2):
    st.warning("⚠️ The date range is invalid. Please select a valid period.")

else:
    sankey_fig= sf.sankey(df=df,sankey_direction=st.session_state.direction , target=st.session_state.selected_label, nb_flux_1=st.session_state.flux1, nb_flux_2=st.session_state.flux2, nb_flux_3=st.session_state.flux3, user_range=st.session_state.user_range, flows_details=st.session_state.flow_details, start_date=st.session_state.date_range[0], end_date=st.session_state.date_range[1], show_params=show_params)

    if sankey_fig is None:
        st.warning(
                f"⚠️No events for the action “{st.session_state.selected_label}” found in the database with the current settings. "         
                "Modify the settings or change the target action if it has no occurrences."
            )
        
    else: 
        st.session_state.sankey_fig = sankey_fig   
        st.plotly_chart(st.session_state.sankey_fig, width='stretch')