from datetime import date, timedelta
import pandas as pd
import os
from dotenv import load_dotenv
from scripts.fds_manager import get_fds_list, fds_to_dates

load_dotenv()
project_path = os.getenv("PROJECT_PATH")

fds_date_mapping = {
        "2025xFD01": (date(2025, 2, 15), date(2025, 4, 26)),
        "2025xFD02": (date(2025, 4, 26), date(2025, 7, 5)),
        "2025xFD03": (date(2025, 7, 5), date(2025, 9, 13)),
        "2025xFD04": (date(2025, 9, 13), date(2025, 11, 15)),
        "2026xMAJOR": (date(2025, 11, 15), date(2026, 2, 7)),
        "2026xFD01": (date(2026, 2, 7), date(2026, 4, 25)),
        "2026xFD02": (date(2026, 4, 25), date(2026, 7, 11)),
        "2026xFD03": (date(2026, 7, 11), date(2026, 9, 12)),
        "2026xFD04": (date(2026, 9, 12), date(2026, 11, 21)),
}

today = date.today()

filtered_mapping = {
        key: (start, end if end <= today or start > today else today)
        for key, (start, end) in fds_date_mapping.items()
        if start <= today
}


def get_fds_list():
    return list(filtered_mapping.keys())

def fds_to_dates(fds, app):
    if app == "xHighlight":
        df = pd.read_csv(project_path + "/data/xH/final_dataset.csv")
    elif app == "3DStory":
        df = pd.read_csv(project_path + "/data/3DStory/final_dataset.csv")
    last_day_extract = df['timestamp'].max()
    last_day_extract_date = date.fromtimestamp(last_day_extract / 1000)

    # Récupérer la liste des clés de FDS
    liste_fds = list(filtered_mapping.keys())

    # Toujours modifier la date de fin de la dernière FDS de la liste
    if liste_fds:
        derniere_fds = liste_fds[-1]
        start, _ = fds_date_mapping[derniere_fds]
        fds_date_mapping[derniere_fds] = (start, last_day_extract_date)

    # Retourner les dates pour la FDS demandée
    return fds_date_mapping.get(fds, (today - timedelta(days=90), today))
   
    return fds_date_mapping.get(fds, (today - timedelta(days=90), today))
