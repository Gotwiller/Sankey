import streamlit as st
from datetime import date
import pandas as pd
from scripts import sankey_function as sf

### Préparation des options du dropdown

labels_df = pd.read_csv("data/xH/all_labels.csv")
#labels_df = pd.read_csv("data/xH/all_labels.csv")

dropdown_options = [
        label for label in labels_df["label"].dropna().unique()
]
dropdown_options.sort()
###Initialisation des paramètres


### Display de la page
st.set_page_config(layout="wide")
show_params = st.checkbox("Display parameters", value=True)

### Affichage des paramètres
if show_params:
    col1, col2 = st.columns(2)

    with col1:
        st.header("Interactive Sankey Tool:")
        #Mapping des options
        direction_mapping = {
            "Negative": 0,
            "Positive": 1
        }
        col11, col12, col13, col14 = st.columns([3,4,2,2])
        d_rs, d_re, d_s, d_e = date(2025,1,1), date(2026,1,1), date(2025,3,20), date(2025,9,20)
        # Date Range
        st.session_state.date_range= col11.date_input("Date:", value=(d_s,d_e), min_value=d_rs, max_value=d_re, format="MM.DD.YYYY")
        # Select label
        st.session_state.selected_label = col12.selectbox("Choose a target label", options=dropdown_options, index=33)
        # Graph direction
        direction_option= col13.radio("Graph direction", options=["Negative", "Positive"], index=1, key="sankey_direction")
        st.session_state.direction = direction_mapping[direction_option]
        # Flows details
        st.session_state.flow_details = col14.checkbox("Flows details", value=False)

        st.session_state.user_range = st.slider("Top X% of users:", min_value=0.0, max_value=100.0, value=(0.0,100.0), step=0.1)

    with col2:   
        st.session_state.flux1 = st.slider("Number of outgoing flows from Stage 0:", min_value=1, max_value=10, value=4, step=1)
        st.session_state.flux2 = st.slider("Number of outgoing flows from Stage 1:", min_value=1, max_value=15, value=6, step=1)
        st.session_state.flux3 = st.slider("Number of outgoing flows from Stage 2:", min_value=1, max_value=20, value=8, step=1)

##Gestion des erreurs et affichage du graphique
if (len(st.session_state.date_range) != 2):
    st.warning("⚠️ The date range is invalid. Please select a valid period.")

else:
    fig= sf.sankey(app=0,sankey_direction=st.session_state.direction , target=st.session_state.selected_label, nb_flux_1=st.session_state.flux1, nb_flux_2=st.session_state.flux2, nb_flux_3=st.session_state.flux3, user_range=st.session_state.user_range, flows_details=st.session_state.flow_details, start_date=st.session_state.date_range[0], end_date=st.session_state.date_range[1])

    if fig is None:
        st.warning(
                f"⚠️No events for the action “{st.session_state.selected_label}” found in the database with the current settings. "         
                "Modify the settings or change the target action if it has no occurrences."
            )
        
    else: 
        fig.update_layout(
            font=dict(color='white', size=14),
        )
        
        st.plotly_chart(fig, use_container_width=True)