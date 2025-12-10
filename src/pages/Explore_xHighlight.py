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
    page_title="3DEXCITE Analytics",
    page_icon="📊",
    )

page = st.radio(
    "Navigation :",
    ["Sankey Tool", "Dashboard"],
    horizontal=True,
    label_visibility="collapsed"
)

df = pd.read_csv(project_path + "/data/xH/final_dataset.csv")

########################################################################### Page Dashboard ########################################################################### 
if page == "Dashboard":
    #d_rs,  d_s = date(2025,3,20), date(2025,3,20)
    #last_timestamp = df['timestamp'].max()
    #last_date = datetime.fromtimestamp(last_timestamp/1000)
    #d_re, d_e = date(last_date.year,last_date.month,last_date.day), date(last_date.year,last_date.month,last_date.day)
    #st.session_state.date_range= st.date_input("Select a Daterange", value=(d_s,d_e), min_value=d_rs, max_value=d_re, format="MM.DD.YYYY")
    colL, colR = st.columns(2)
    ######################################## Colonne gauche
    with colL:
        checkbox=0
        st.plotly_chart(mf.matrix_activity(df, checkbox), use_container_width=True)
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
        nb_experience = df["expID"].nunique()

        ## Métrique stickiness
        stickiness_3M = stickiness_average(df, periods=3, period_days=30)
        stickiness_3M_precedents = stickiness_average(df[(df['timestamp'] < timestamp_90j)], periods=3, period_days=30)
        ######################################## Colonne droite gauche   
        with colRL:    
            st.metric(label="Total Tracked User Actions - Last 90 days", value=f"{nb_events_90j}", delta= f"{round(nb_events_90j / nb_events_90j_precedents * 100 - 100, 1)}% compared to previous 90 days", border = True)
            st.metric(label="Experience per user", value=f"{round(nb_experience / nb_users_90j, 1)}", delta="No data from previous period - Cause : New tracker" , border = True)
        ######################################## Colonne droite droite
        with colRR:
            st.metric(label="Total Unique Users - Last 90 days", value=f"{nb_users_90j}", delta=f"{round((nb_users_90j - nb_users_90j_precedents) / nb_users_90j_precedents * 100, 1) if nb_users_90j_precedents > 0 else 'N/A'}% compared to previous 90 days", border = True)
            st.metric(label="Stickiness - Last 3 Months (excluding Weekends)", value = f"{stickiness_3M}%", delta=f"{round(stickiness_3M / stickiness_3M_precedents * 100 - 100, 1)}% compared to previous 3 months", border= True)
########################################################################### Page Sankey ########################################################################### 
elif page == "Sankey Tool":
    ### Préparation des options du dropdown
    labels_df = pd.read_csv(project_path + "/data/xH/all_labels.csv")

    dropdown_options = [
            label for label in labels_df["label"].dropna().unique()
    ]
    dropdown_options.sort()
    ###Initialisation des paramètres


    ### Display de la page
    show_params = st.checkbox("Display parameters", value=True)

    ### Affichage des paramètres
    if show_params:
        col1, col2 = st.columns([3,2])

        with col1:
            st.header("Interactive Sankey Tool:")
            #Mapping des options
            direction_mapping = {
                "End": 0,
                "Start": 1
            }
            col11, col12, col13, col14 = st.columns([3,3,2,2])

            # Gestion des dates 
            d_rs,  d_s = date(2025,3,20), date(2025,3,20)

            # Valeurs par défaut
            last_timestamp = df['timestamp'].max()
            last_date = datetime.fromtimestamp(last_timestamp/1000)
            d_re, d_e = date(last_date.year,last_date.month,last_date.day), date(last_date.year,last_date.month,last_date.day)

            # Date Range
            st.session_state.date_range= col11.date_input("Select a Daterange", value=(d_s,d_e), min_value=d_rs, max_value=d_re, format="MM.DD.YYYY")
            # Select label
            st.session_state.selected_label = col12.selectbox("Choose a command to track", options=dropdown_options, index=33)
            # Graph direction
            direction_option= col13.radio("Command Position", options=["Start", "End"], index=0, key="sankey_direction")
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
        sankey_fig= sf.sankey(df=df, app=0,sankey_direction=st.session_state.direction , target=st.session_state.selected_label, nb_flux_1=st.session_state.flux1, nb_flux_2=st.session_state.flux2, nb_flux_3=st.session_state.flux3, user_range=st.session_state.user_range, flows_details=st.session_state.flow_details, start_date=st.session_state.date_range[0], end_date=st.session_state.date_range[1])

        if sankey_fig is None:
            st.warning(
                    f"⚠️No events for the action “{st.session_state.selected_label}” found in the database with the current settings. "         
                    "Modify the settings or change the target action if it has no occurrences."
                )
            
        else: 
            sankey_fig.update_layout(
                font=dict(color='white', size=14),
            )

    st.session_state.sankey_fig = sankey_fig   
    st.plotly_chart(st.session_state.sankey_fig, use_container_width=True)