import streamlit as st
from datetime import date, datetime, timedelta
import pandas as pd
from scripts import sankey_function as sf
from scripts.activity import matrix_function as mf
from scripts.activity.stickiness import stickiness_average
import os
from dotenv import load_dotenv
from scripts.fds_manager import get_fds_list, fds_to_dates


# Gestion de la variable d'environnement nécessaire à bash pour executer le code
load_dotenv()
project_path = os.getenv("PROJECT_PATH")

st.set_page_config(
    layout="wide",
    page_title="T3 xHighight",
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

####### Sélection du dataset ########
df = pd.read_csv(project_path + "/data/xH/final_dataset.csv")
# Conversion des timestamps en objets `date`
first_date = datetime.fromtimestamp(df['timestamp'].min() / 1000).date()
last_date = datetime.fromtimestamp(df['timestamp'].max() / 1000).date()

########### Titre ###########
st.header("Advanced Metrics")

########### Filtres ##########
parL, parR = st.columns(2)

# Affectation des valeurs daterange
d_s, d_rs = first_date, first_date
d_e, d_re = last_date, last_date

#Init des variables de session
if 'date_range' not in st.session_state:
    st.session_state.date_range = (last_date - timedelta(days=30), last_date)
if 'selected_fd' not in st.session_state:
    st.session_state.selected_fd = None

# Filtre de FD
new_selected_fd = parR.selectbox("Select an FD", options=get_fds_list(), index=None)
st.session_state.selected_fd = new_selected_fd

if st.session_state.selected_fd is not None:
    d_s, d_e = fds_to_dates(st.session_state.selected_fd)
    st.session_state.date_range = (d_s, d_e)

print(st.session_state.date_range)

# Filtre de date
new_date_range= parL.date_input("Select a Daterange", value=(d_s,d_e), min_value=d_rs, max_value=d_re, format="YYYY.MM.DD")
st.session_state.date_range = new_date_range

# Ajustement si même jour sélectionné
if d_s == d_e:
    d_e += timedelta(days=1)

##Gestion des erreurs et affichage des métriques
if (len(st.session_state.date_range) != 2):
    st.warning("⚠️ The date range is invalid. Please select a valid period.")

else:
    #with colL:
    #    checkbox=0
    #    st.plotly_chart(mf.matrix_activity(df, checkbox), width='stretch')
    #    checkbox = st.checkbox("Display unique users insted of number of events")

    col1, col2, col3, col4 = st.columns(4)

    ## Periode actuelle
    datetime_start = datetime.combine(st.session_state.date_range[0], datetime.min.time())
    datetime_end = datetime.combine(st.session_state.date_range[1], datetime.min.time())
    t_period_end = int(datetime_end.timestamp() * 1000)
    t_period_start = int(datetime_start.timestamp() * 1000)
    duree_periode = t_period_end - t_period_start
    df_actuel = df[(df['timestamp'] >= t_period_start) & (df['timestamp'] <= t_period_end)]

    ## Periode précédente
    t_min_df = df['timestamp'].min()
    t_previous_period_start = t_period_start - duree_periode
    t_previous_period_start_effective = max(t_previous_period_start, t_min_df)
    duree_last_period = t_period_start - t_previous_period_start_effective
    one_week = 7 * 24 * 60 * 60 * 1000
    df_precedent = df[(df['timestamp'] >= t_previous_period_start_effective) & (df['timestamp'] < t_period_start)]

    ## Métrique events
    nb_events_jour = round(len(df_actuel) / (duree_periode / (1000 * 60 * 60 * 24)))
    nb_events_jour_last_period = round(len(df_precedent) / (duree_last_period / (1000 * 60 * 60 * 24)))
    trend_events = round(nb_events_jour / nb_events_jour_last_period * 100 - 100, 1) if duree_last_period > one_week else None  #####  MODIFIER VALEUR one_week

    ## Tendance calculée ?
    if duree_last_period == duree_periode:
        tc = True
    else: 
        tc = False

    ## Métrique users
    nb_users = df_actuel['user.hash'].nunique()
    nb_users_last_period = df_precedent['user.hash'].nunique()
    ##Normalisation
    trend_users = round((nb_users/duree_periode) / (nb_users_last_period/duree_last_period) * 100 - 100, 1) if duree_last_period > one_week else None  #####  MODIFIER VALEUR one_week

    ## Métrique experience
    if datetime_start < datetime(2025, 9, 14):
        df_user_exp = df[df['timestamp'] >= datetime(2025, 9, 14).timestamp()*1000]
    else :
        df_user_exp = df_actuel
    nb_users = df_user_exp['user.hash'].nunique()
    nb_experience_per_user = round(df_user_exp["expID"].nunique() / nb_users, 1)
    
    
    
    if tc == True:
        df_user_exp_last_period = df_precedent[df_precedent['timestamp'] >= datetime(2025, 9, 14).timestamp()*1000]
        nb_experience_per_user_last_period = round(df_user_exp_last_period["expID"].nunique() / nb_users_last_period, 1)
        trend_exp_per_user = round((nb_experience_per_user / nb_experience_per_user_last_period * 100 - 100), 1) if nb_experience_per_user_last_period != 0 else None
    else:
        trend_exp_per_user = "Select a smaller date range to have trend"



    ## Métrique stickiness
    stickiness_period = stickiness_average(df, t_start=t_period_start, t_end=t_period_end)
    ##stickiness_last_period = stickiness_average(df, t_start=t_previous_period_start_effective, t_end=t_period_start)
    ##trend_stickiness = round(stickiness_period / stickiness_last_period * 100 - 100, 1) if duree_last_period > one_week else None  #####  MODIFIER VALEUR one_week
    

    ######################################## Colonne droite gauche   
    with col1:    
        st.metric(label="Tracked User Actions/Day", value=f"{nb_events_jour}", delta= f"{trend_events}% compared to previous period" if trend_events is not None else "No data from previous period", border = True)
    with col2:
        st.metric(label="Total Unique Users", value=f"{nb_users}", delta=f"{trend_users}% compared to previous period" if trend_users is not None else "No data from previous period", border = True)
    with col3:    
        st.metric(label="Experience per user (Data From September 14th)", value=f"{nb_experience_per_user}", delta= trend_exp_per_user,border = True)
    ######################################## Colonne droite droite

    with col4: 
        st.metric(label="Stickiness", value = f"{stickiness_period}", delta=f"{"à implémenter"}% compared to previous period", border= True)
        with st.expander("See Stickiness Description", expanded=False):
            st.write(
                "**Stickiness** is the ratio **WAU/MAU** (Weekly Active Users / Monthly Active Users). "
                "The result is the % of monthly active users also active each week."            )
        

