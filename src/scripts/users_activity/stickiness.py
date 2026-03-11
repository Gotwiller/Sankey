from datetime import datetime
import pandas as pd

def stickiness_average(df, t_start=None, t_end=None):# Gestion de la plage de dates
    df = df[(df['timestamp'] >= t_start) & (df['timestamp'] <= t_end)].copy()

    # Conversion timestamp → datetime
    df["date"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True).dt.tz_convert("Europe/Paris")
    df["date_only"] = df["date"].dt.date

    # Exclure les week-ends (samedi=5, dimanche=6)
    #df = df[df["date"].dt.weekday < 7]

    # Vérifier la durée de la période
    if (df["date"].max() - df["date"].min()).days < 28:  # Moins d'un mois
        return None

    # Ajouter les colonnes pour l'année et la semaine
    df["week"] = df["date"].dt.isocalendar().week
    df["year"] = df["date"].dt.isocalendar().year

    # Compter le nombre de jours uniques par semaine (lun-ven)
    week_day_counts = df.groupby(["year", "week"])["date_only"].nunique()

    # Filtrer les semaines complètes (5 jours)
    complete_weeks = week_day_counts[week_day_counts > 4]

    if len(complete_weeks) == 0:
        return None

    # Filtrer le DataFrame pour ne garder que les semaines complètes
    complete_weeks_list = complete_weeks.index.tolist()
    df_complete = df[df.set_index(["year", "week"]).index.isin(complete_weeks_list)]

    # Calculer les WAU (utilisateurs uniques par semaine complète)
    week_user_counts = df_complete.groupby(["year", "week"])["user.hash"].nunique()
    avg_wau = week_user_counts.mean()

    # Calculer le MAU (utilisateurs uniques sur les semaines complètes)
    mau = df_complete["user.hash"].nunique()

    # Calculer le nombre de mois couverts par les semaines complètes
    min_date = df_complete["date"].min()
    max_date = df_complete["date"].max()
    nb_months = max(1, (max_date - min_date).days / 30.44)

    # Normaliser le MAU
    normalized_mau = mau / nb_months

    # Stickiness
    stickiness = f"{round(avg_wau / normalized_mau *100, 1)}%"

    return stickiness

""" Exemple d'utilisation"""
"""
import os 
from dotenv import load_dotenv
load_dotenv()
project_path = os.getenv("PROJECT_PATH")
df = pd.read_csv(project_path + "/data/xH/final_dataset.csv")
res = stickiness_average(df, t_start=datetime(2025, 7, 2).timestamp()*1000, t_end=datetime(2025, 8, 16).timestamp()*1000)
print(res)
"""