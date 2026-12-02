import os
import pandas as pd
from dotenv import load_dotenv

def csv_concat(app, liste_fichiers):
    apps = ["xH", "3DStory"]
    if app not in apps:
        raise ValueError(f"App must be one of {apps}")
    load_dotenv()
    project_path = os.getenv("PROJECT_PATH")
    download_dir = os.path.join(project_path, "extract_auto", "Downloads", app)
    
    if liste_fichiers == []:
        raise ValueError("La liste des fichiers est vide. Veuillez vérifier les dates et les données disponibles.")
    
    elif len(liste_fichiers) == 1:
        return os.path.join(project_path, "extract_auto", "Downloads", app, liste_fichiers[0])

    # Liste pour stocker les DataFrames
    df = pd.DataFrame()

    # Parcourir tous les fichiers du dossier
    for fichier in os.listdir(download_dir):
        if fichier.endswith(".csv") and fichier in liste_fichiers:
            chemin_fichier = os.path.join(download_dir, fichier)
            df_fichier = pd.read_csv(chemin_fichier)
            df = pd.concat([df, df_fichier], ignore_index=True)

    # Sauvegarder le résultat dans un nouveau fichier CSV
    first_file = liste_fichiers[0]
    last_file = liste_fichiers[-1]
    first_date = first_file.split("_")[1]
    last_date = last_file.split("_")[-1]
    merged_filename = f"Merged_Data_{first_date}_{last_date}.csv"

    chemin = os.path.join(project_path, "extract_auto", "Downloads", app, "Periods", merged_filename)
    df.to_csv(chemin, index=False)

    return chemin

if __name__ == "__main__":
    csv_concat()