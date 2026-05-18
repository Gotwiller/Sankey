import streamlit as st
from datetime import date, datetime, timedelta
import pandas as pd
from scripts import sankey_function as sf
from scripts.users_activity import matrix_function as mf
from scripts.users_activity.stickiness import stickiness_average
from scripts.users_activity.time_to_publish import time_to_publish, time_to_publish_detailed
from scripts.users_activity.publishers_rate import publi_rate
import os
from dotenv import load_dotenv
from scripts.fds_manager import get_fds_list, fds_to_dates


# Gestion de la variable d'environnement nécessaire à bash pour executer le code
load_dotenv()
project_path = os.getenv("PROJECT_PATH")

##############################
####     Mise en page     ####
##############################

st.set_page_config(
    layout="wide",
    page_title="TX xHighight",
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

###########  Init des variables de session  ##################
if 'date_range' not in st.session_state:
    d_s, d_e = last_date - timedelta(days=90), last_date
    st.session_state.date_range = (d_s, d_e)
if 'selected_fd' not in st.session_state:
    st.session_state.selected_fd = None
if "show_ttp_advanced" not in st.session_state:
    st.session_state.show_ttp_advanced = False

# ------------------------
# Callback quand FD change
# ------------------------
def update_date_from_fd():
    if st.session_state.selected_fd is not None:
        d_s, d_e = fds_to_dates(st.session_state.selected_fd, "xHighlight")
        st.session_state.date_range = (d_s, d_e)

# ------------------------
# Callback quand date change
# ------------------------
def reset_fd():
    st.session_state.selected_fd = None

############ Filtre de FD  ############
liste_fds = get_fds_list()
liste_fds.remove("2025xFD01")  

st.selectbox(
    "Select a FD",
    options=liste_fds,
    index=None,
    key="selected_fd",
    on_change=update_date_from_fd,
)

if len(st.session_state.date_range) == 2:
        _,b = st.session_state.date_range
else:
    b = None

if b is None:
    st.date_input(
        "Or select a period",
        key="date_range",
        min_value=first_date,
        max_value=last_date,
        format="YYYY.MM.DD"
    )
else:
    d_s, d_e = st.session_state.date_range

    st.date_input(
        "Or select a period",
        key="date_range",
        min_value=first_date,
        max_value=last_date,
        format="YYYY.MM.DD",
        on_change=reset_fd,
    )
    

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

           
        ##############################
        ####   Période actuelle   ####
        ##############################

        datetime_start = datetime.combine(st.session_state.date_range[0], datetime.min.time())
        datetime_end = datetime.combine(st.session_state.date_range[1], datetime.min.time())
        t_period_end = int(datetime_end.timestamp() * 1000)
        t_period_start = int(datetime_start.timestamp() * 1000)
        duree_periode = t_period_end - t_period_start
        df_actuel = df[(df['timestamp'] >= t_period_start) & (df['timestamp'] <= t_period_end)]

           
        ##############################
        ####  Période précedente  ####
        ##############################

        ##### Cas FD sélectionnée  ####
        if st.session_state.selected_fd is not None and liste_fds[0] != st.session_state.selected_fd:
            period_fd = "FD"
            period_fd_no_trend = None
            selected_fd_previous = liste_fds[liste_fds.index(st.session_state.selected_fd) - 1]
            previous_period_start, _ = fds_to_dates(selected_fd_previous, "xHighlight")
            previous_period_start = datetime.combine(previous_period_start, datetime.min.time())
            t_previous_period_start = int(previous_period_start.timestamp() * 1000)

            ## Variable pour les visus utilisant l'exp ID, dispo depuis le 14 Septembre
            if st.session_state.selected_fd in [liste_fds[1], liste_fds[2]]:
                period_fd_no_trend_exp_id = "Select another FD - No data from previous FD"
            else:
                period_fd_no_trend_exp_id = None
        
        ###### Cas période sélectionnée  #####
        else:
            period_fd = "period"
            if liste_fds[0] == st.session_state.selected_fd:
                period_fd_no_trend = "Select another FD - No data from previous FD"
                period_fd_no_trend_exp_id = period_fd_no_trend
            else:
                period_fd_no_trend = "Select an other period to have a trend" 
            t_min_df = df['timestamp'].min()
            t_previous_period_start = t_period_start - duree_periode
            ##### Debut effectif de la période précédente, si periode dépasse les données dispo
            t_previous_period_start = max(t_previous_period_start, t_min_df)
            
            if t_previous_period_start<datetime(2025, 9, 13).timestamp()*1000:
                period_fd_no_trend_exp_id = period_fd_no_trend
            else: 
                period_fd_no_trend_exp_id = None
        
        duree_last_period = t_period_start - t_previous_period_start
        df_precedent = df[(df['timestamp'] >= t_previous_period_start) & (df['timestamp'] < t_period_start)]

        ###### Tendance calculée ?  #########
        if duree_last_period == duree_periode:
            periode_egales = True
        else: 
            periode_egales = False

        
        ##############################
        ####       Métriques      ####
        ##############################

        ## Métrique events
        nb_events_jour = round(len(df_actuel) / (duree_periode / (1000 * 60 * 60 * 24)))
        nb_events_jour_last_period = round(len(df_precedent) / (duree_last_period / (1000 * 60 * 60 * 24)))
        if (nb_events_jour !=0) and (nb_events_jour_last_period!=0):
            trend_events = f"{round(nb_events_jour / nb_events_jour_last_period * 100 - 100, 1)}% compared to previous {period_fd}" if period_fd_no_trend is None or periode_egales == True else period_fd_no_trend
        else:
            trend_events = period_fd_no_trend
        color_events = "off" if trend_events == period_fd_no_trend else "normal"
        arrow_events = color_events if color_events == "off" else "auto"


        ## Métrique users
        nb_users = df_actuel['user.hash'].nunique()
        nb_users_last_period = df_precedent['user.hash'].nunique()
        ##Normalisation
        #trend_users = f"{round((nb_users/duree_periode) / (nb_users_last_period/duree_last_period) * 100 - 100, 1)}% compared to previous {period_fd}" if period_fd_no_trend is None or periode_egales == True else period_fd_no_trend


        ## Métrique experience
        if datetime_end < datetime(2025, 9, 14):
            nb_experience_per_user = "No data"
        else:
            if datetime_start < datetime(2025, 9, 14):
                df_user_exp = df_actuel[df_actuel['timestamp'] >= datetime(2025, 9, 13).timestamp()*1000]
            else :
                df_user_exp = df_actuel
            nb_users = df_user_exp['user.hash'].nunique()
            
            if (nb_users !=0):
                nb_experience_per_user = round(df_user_exp["expID"].nunique() / nb_users, 1)
            else : 
                nb_experience_per_user = "No Data"
        
        if (period_fd_no_trend_exp_id is None or periode_egales == True) and (t_previous_period_start>=datetime(2025, 9, 13).timestamp()*1000) and not (nb_experience_per_user == "No Data") and (nb_users_last_period !=0):
            nb_experience_per_user_last_period = round(df_precedent["expID"].nunique() / nb_users_last_period, 1)
            if nb_experience_per_user_last_period!=0:
                trend_exp_per_user = f"{round((nb_experience_per_user / nb_experience_per_user_last_period * 100 - 100), 1)}% compared to previous {period_fd}"
            else:
                trend_exp_per_user = "Select an other period to have a trend"

        else:
            trend_exp_per_user = "Select an other period to have a trend"

        color_exp_per_user = "off" if trend_exp_per_user == "Select an other period to have a trend" else "normal"
        arrow_exp_per_user = color_exp_per_user if color_exp_per_user == "off" else "auto"



        ## Métrique stickiness
        stickiness_period = stickiness_average(df_actuel, t_start=t_period_start, t_end=t_period_end)
        ##stickiness_last_period = stickiness_average(df_actuel, t_start=t_previous_period_start_effective, t_end=t_period_start)
        ##trend_stickiness = round(stickiness_period / stickiness_last_period * 100 - 100, 1) if duree_last_period > one_week else None  #####  MODIFIER VALEUR one_week
        

        ############## Time To Publish ##############
        # * Gestion du quadruple cas de trend 
        ## Cas période avant 14 Septembre
        if t_period_end<=int(datetime(2025, 9, 13).timestamp()*1000):
            time_to_publish_period = None
            time_to_publish_detailed_period = None
            trend_time_to_publish = period_fd_no_trend_exp_id
        
        else:
            time_to_publish_period = time_to_publish(df,df_actuel)[0]

            ## Cas ou auncune nouvelle exp n a été créé
            if time_to_publish_period == "No experience created":
                time_to_publish_detailed_period = None
                trend_time_to_publish = period_fd_no_trend_exp_id

            ## Cas période OK mais pas de trend
            elif period_fd_no_trend_exp_id is not None:
                time_to_publish_period = f"{time_to_publish_period} hours"
                time_to_publish_detailed_period = time_to_publish_detailed(df, df_actuel)
                trend_time_to_publish = period_fd_no_trend_exp_id

            ## Cas période + trend OK
            elif (period_fd_no_trend_exp_id is None or periode_egales == True) and t_previous_period_start>=int(datetime(2025, 9, 13).timestamp()*1000):
                time_to_publish_last_period = time_to_publish(df,df_precedent)[0]
                trend_time_to_publish = f"{round((time_to_publish_period - time_to_publish_last_period), 1)} hours compared to previous {period_fd}"
                time_to_publish_period = f"{time_to_publish_period} hours"
                time_to_publish_detailed_period = time_to_publish_detailed(df, df_actuel)
       

        time_to_publish_value = time_to_publish_period if time_to_publish_period is not None else "No data"
        color_time_to_publish = "off" if trend_time_to_publish == period_fd_no_trend_exp_id else "normal"
        arrow_time_to_publish = "off" if color_time_to_publish == "off" else "auto"

        ############# Graph avancé
        ##def toggle_graph():
        ##    st.session_state.show_ttp_advanced = not st.session_state.show_ttp_advanced


        ##Publishers Rate
        publishers_rate_period = publi_rate(df_actuel)
        publishers_rate_last_period = publi_rate(df_precedent)
        if (publishers_rate_period !=0) and (publishers_rate_last_period !=0):
            trend_publishers_rate = f"{round((publishers_rate_period - publishers_rate_last_period) / publishers_rate_last_period * 100, 1)}% compared to previous {period_fd}" if period_fd_no_trend is None or periode_egales == True else period_fd_no_trend
        else:
            trend_publishers_rate = period_fd_no_trend
        color_publishers_rate = "off" if trend_publishers_rate == period_fd_no_trend else "normal"
        arrow_publishers_rate = "off" if color_publishers_rate =="off" else "auto"

        ########################################################################## Mise en page ##########################################################################
        col1, col2 = st.columns(2)
        with col1: 
        ################################### Stickiness #################################
            if stickiness_period is None:
                st.error("Stickiness : Period must cover at least 1 month")
            else:
                st.metric(label="Stickiness", value=f"{stickiness_period}", border=True)
            
            #### Description
            with st.expander("See Stickiness Description", expanded=False, icon="ℹ️"):
                st.write(
                    "**Stickiness** is the ratio **WAU/MAU** (Weekly Active Users / Monthly Active Users). "
                    "The result is the % of monthly active users also active each week."            )
                
        ################################### Publishers Rate #################################
            st.metric(label="Publishers' Rate", value=f"{publishers_rate_period}%", delta=trend_publishers_rate, delta_color=color_publishers_rate,delta_arrow=arrow_publishers_rate, border=True)

            #### Description
            with st.expander("See Publishers' Rate Description", expanded=False, icon="ℹ️"):
                st.write(
                    "**Publishers' Rate** is the percentage of users who published at least once among all users. "
                )

        ################################# Experience per user #################################    
            st.metric(label="Experience per user (Data From September 14th)", value=f"{nb_experience_per_user}", delta= trend_exp_per_user, delta_color= color_exp_per_user, delta_arrow=arrow_exp_per_user, border = True)
        
        
        ################################# TimeToPublish #################################
        with col2: 
            st.metric(label="Time to Publish (Data From September 14th)", value=time_to_publish_value, delta=trend_time_to_publish, delta_color= color_time_to_publish, delta_arrow= arrow_time_to_publish, border = True)
   
            #### Description
            with st.expander("See Time to Publish Description", expanded=False, icon="ℹ️"):
                st.write(
                    "**Time to publish** corresponds to the time elapsed between the creation of an experience and its first publication. This metric **only** includes experiences created during the selected period/FD."
                )

            ##### Graph
            if time_to_publish_detailed_period is not None:
                with st.expander("Time to Publish Graph", icon="📊"):
                    st.plotly_chart(time_to_publish_detailed_period)

        ################################ User Action/Day #################################
            st.metric(label="Tracked User Actions/Day", value=f"{nb_events_jour}", delta= trend_events, delta_color= color_events, delta_arrow=arrow_events, border = True)
            
