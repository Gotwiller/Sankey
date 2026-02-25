import pandas as pd
from dotenv import load_dotenv
import os

def cleaning(chemin):
    load_dotenv()
    project_path = os.getenv("PROJECT_PATH")

    df = pd.read_csv(chemin)

    if "user.hash: Descending" in df.columns:
        df = df.rename(columns={"user.hash: Descending": "user.hash"})

    df = df.sort_values(['user.hash', 'timestamp']).reset_index(drop=True)
    
    ## Stockage des events dans la même colonne
    df['label'] = df.apply(lambda row: row['pd1'] if row['label'] == 'startCommand' else row['label'], axis=1)
    df['label'] = df.apply(lambda row: row['Action'] if row['Action'] == 'NewSceneFromScratch' else row['label'], axis=1)
    df['label'] = df.apply(lambda row: row['Action'] if row['Action'] == 'CaptureScene' else row['label'], axis=1)
    df['label'] = df.apply(lambda row: row['pd1'] if row['label'] == 'xH_Timeline_Navigation_Button' else row['label'], axis=1)
    df.rename(
        columns={"pd20": "expID"},
        inplace=True
    ) 

    ## Drop de variables
    df = df[df["label"] != "graphicCard"].reset_index(drop=True)
    df = df[df["label"] != "VCXCreateScenarioCmd"].reset_index(drop=True)
    df = df[df["label"] != "commands"].reset_index(drop=True)
    df = df[df["label"] != "__missing__"].reset_index(drop=True)
    l_drop = ["no-key","getVISnVIOStatus-retry-on-timeout","resources/enoauthoring/fetch/v1","resources/enoauthoring/expand/v2/progressive","VIKnSmall","deactivated", "ENO3DViewBoundingBoxes", "application", "resources/modeler/pno/person", "ENO3DViewPickingFilter", "Experience visu stats (during save)", "resources/vplmte/getallctx", "notVIKnSmall", "cvservlet/fetch/v2", "expandv2", "3d_imm_loading", "getRootStats", "Experience data stats (during save)"]
    df = df[~df["label"].isin(l_drop)].reset_index(drop=True)

    ##Renommer les labels
    labels_df = pd.read_csv(project_path + "/extract_auto/functions/rename_labels.csv", sep=';')  

    # Créer un dictionnaire de correspondance label -> action
    label_mapping = dict(zip(labels_df["Label"], labels_df["Action"]))

    # Remplacer les labels dans events_df
    df["label"] = df["label"].map(label_mapping).fillna(df["label"])

    # Drop des doublons 
    df.drop_duplicates(inplace=True)

    # Cas du New scene créant un restore et add_camera_key
    def drop_events_around_new(df):
        events_to_drop = set()
        for i in range(len(df)):
            if df.iloc[i]['label'] == 'NewScene':
                # Déterminer la plage autour de 'new'
                start = max(0, i - 2)
                end = min(len(df), i + 3)  # +4 car la range est exclusive
                # Parcourir la plage et marquer les événements 'add' et 'restore' pour suppression
                for j in range(start, end):
                    if df.iloc[j]['label'] in ['AddCameraKey', 'RestoreByPropertiesPanel']:
                        events_to_drop.add(j)
        # Supprimer les événements marqués
        df = df.drop(events_to_drop, errors='ignore').reset_index(drop=True)
        return df

    # Appliquer la fonction
    df = drop_events_around_new(df)

    # Supprimer "VCX" au début et "Cmd" à la fin de chaque valeur dans la colonne "label"
    df["label"] = df["label"].str.replace(r'^VCX', '', regex=True)
    df["label"] = df["label"].str.replace(r'Cmd$', '', regex=True)

    df.to_csv(chemin, index=False)

    return chemin

if __name__ == "__main__":
    cleaning()
