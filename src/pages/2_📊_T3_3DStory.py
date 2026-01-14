import streamlit as st
from datetime import date, datetime, timedelta
import pandas as pd
from scripts import sankey_function as sf
from scripts.activity import matrix_function as mf
from scripts.activity.stickiness import stickiness_average
import os
from dotenv import load_dotenv


# Gestion de la variable d'environnement nécessaire à bash pour executer le code
load_dotenv()
project_path = os.getenv("PROJECT_PATH")

st.set_page_config(
    layout="wide",
    page_title="T3 3DStory",
    page_icon="📊"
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

df = pd.read_csv(project_path + "/data/3DStory/final_dataset.csv")
colL, colR = st.columns(2)
######################################## Colonne gauche
with colL:
    checkbox=0
    st.plotly_chart(mf.matrix_activity(df, checkbox), width='stretch')
    checkbox = st.checkbox("Display unique users insted of number of events")

######################################## Colonne droite
with colR:
    colRL, colRR = st.columns(2)
    
    ## Définition de la date référence 
    last_timestamp = df['timestamp'].max()
    last_date = datetime.fromtimestamp(last_timestamp/1000) 

    ##Repères de timestamp
    timestamp_90j = int((last_date - timedelta(days=90)).timestamp() * 1000)
    timestamp_180j = int((last_date - timedelta(days=180)).timestamp() * 1000)

    ## Métrique events
    nb_events_90j = len(df[df['timestamp'] >= timestamp_90j])
    nb_events_90j_precedents = len(df[(df['timestamp'] >= timestamp_180j) & (df['timestamp'] < timestamp_90j)])

    ## Métrique users
    nb_users_90j = df[df['timestamp'] >= timestamp_90j]['user.hash'].nunique()
    nb_users_90j_precedents = df[(df['timestamp'] >= timestamp_180j) & (df['timestamp'] < timestamp_90j)]['user.hash'].nunique()

    ## Métrique experience
    #nb_experience = df["expID"].nunique()

    ## Métrique stickiness
    stickiness_3M = stickiness_average(df, periods=3, period_days=30)
    stickiness_3M_precedents = stickiness_average(df[(df['timestamp'] < timestamp_90j)], periods=3, period_days=30)
    ######################################## Colonne droite gauche   
    with colRL:    
         st.metric(label="Total Tracked User Actions - Last 90 days", value=f"{nb_events_90j}", delta= f"{round(nb_events_90j / nb_events_90j_precedents * 100 - 100, 1)}% compared to previous 90 days", border = True)
    #    st.metric(label="Experience per user", value=f"{round(nb_experience / nb_users_90j, 1)}", delta="No data from previous period - Cause : New tracker" , border = True)
    ######################################## Colonne droite droite
    with colRR:
        st.metric(label="Total Unique Users - Last 90 days", value=f"{nb_users_90j}", delta=f"{round((nb_users_90j - nb_users_90j_precedents) / nb_users_90j_precedents * 100, 1) if nb_users_90j_precedents > 0 else 'N/A'}% compared to previous 90 days", border = True)
        st.metric(label="Stickiness - Last 3 Months (excluding Weekends)", value = f"{stickiness_3M}%", delta=f"{round(stickiness_3M / stickiness_3M_precedents * 100 - 100, 1)}% compared to previous 3 months", border= True)
########################################################################### Page Sankey ########################################################################### 