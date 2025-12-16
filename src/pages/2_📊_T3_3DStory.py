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
    page_title="T3 3DStory",
    page_icon="📊"

df = pd.read_csv(project_path + "/data/3DStory/final_dataset.csv")
matrix_fig = mf.matrix_activity(df)
st.session_state.matrix_fig = matrix_fig

if "matrix_fig" in st.session_state:
    st.plotly_chart(st.session_state.matrix_fig, use_container_width=True)

)