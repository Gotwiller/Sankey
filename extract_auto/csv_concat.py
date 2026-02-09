import os
import pandas as pd

# Chemin du dossier contenant les fichiers CSV
dossier = "extract_auto/Downloads"

# Liste pour stocker les DataFrames
dataframes = []

# Parcourir tous les fichiers du dossier
for fichier in os.listdir(dossier):
    if fichier.endswith(".csv"):
        chemin_fichier = os.path.join(dossier, fichier)
        df = pd.read_csv(chemin_fichier)
        dataframes.append(df)

# Concaténer tous les DataFrames
resultat = pd.concat(dataframes, ignore_index=True)

# Sauvegarder le résultat dans un nouveau fichier CSV
resultat.to_csv("dataset_nov_fev.csv", index=False)
