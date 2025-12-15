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
    page_title="T3 xHighight",
    page_icon="📊"
    )