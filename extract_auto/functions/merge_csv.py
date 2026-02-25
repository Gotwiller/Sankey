import os 
from dotenv import load_dotenv
import pandas as pd

def merge_csv(app, data_clean_path):
    apps = ["xH", "3DStory"]
    if app not in apps:
        raise ValueError(f"App must be one of {apps}")
    load_dotenv()
    project_path = os.getenv("PROJECT_PATH")

    dataset_all = pd.read_csv(os.path.join(project_path, "data", app, "final_dataset.csv"))
    dataset_to_add = pd.read_csv(data_clean_path)
    dataset_to_add.rename(
        columns={"user.hash: Descending": "user.hash"},
        inplace=True
    )

    merged_dataset = pd.concat([dataset_all, dataset_to_add], ignore_index=True)
    merged_dataset.drop_duplicates(inplace=True)

    if len(dataset_all) <= len(merged_dataset):
        merged_dataset.to_csv(os.path.join(project_path, "data", app, "final_dataset.csv"), index=False)
        print(f"Le dataset a été mis à jour avec {len(merged_dataset) - len(dataset_all)} nouvelles lignes.")

    else:
        print("Erreur les données ont été corrompus : le dataset n'a pas été mis à jour.")


    

 