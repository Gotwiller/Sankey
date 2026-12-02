from functions.download import download_data
from functions.csv_concat import csv_concat
from functions.cleaning import cleaning
from functions.merge_csv import merge_csv
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv


load_dotenv()
project_path = os.getenv("PROJECT_PATH")

###### Selection de l'app
app = "xH"
#app ="3DStory"

if __name__ == "__main__":
    auto = True

    if auto == True:
        yesterday = datetime.now() - timedelta(days=1)
        today = datetime.now()
        
        (yesterday_day, yesterday_month, yesterday_year) = (yesterday.day, yesterday.month, yesterday.year)
        (today_day, today_month, today_year) = (today.day, today.month, today.year)
        yesterday_str = f"{yesterday_year}-{yesterday_month:02d}-{yesterday_day:02d}"
        today_str = f"{today_year}-{today_month:02d}-{today_day:02d}"

        nom_fichier = f"Data_{yesterday_str}_{today_str}.csv"
        if nom_fichier in os.listdir(os.path.join(project_path, "extract_auto", "Downloads", app)):
            print(f"Le fichier {nom_fichier} existe déjà dans le dossier de téléchargement. Aucune nouvelle donnée n'a été téléchargée.")
            data_path = os.path.join(project_path, "extract_auto", "Downloads", app, nom_fichier)
        else:
            liste_fichiers = download_data(app=app, date_min=yesterday_str, date_max=today_str)
            data_path = csv_concat(app, liste_fichiers)
            data_clean_path = cleaning(data_path)
            merge_csv(app, data_clean_path)
        
    else:
        yesterday_str = "2026-02-08"
        today_str = "2026-02-09"

        liste_fichiers = download_data(app=app, date_min=yesterday_str, date_max=today_str)
        data_path = csv_concat(app, liste_fichiers)

        data_clean_path = cleaning(data_path)
        merge_csv(app, data_clean_path)
        


    








