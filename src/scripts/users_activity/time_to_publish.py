from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np


def get_publish_labels(type_of_publish):
    if type_of_publish == "all":
        return ['PublishVideo', 'PublishDSXM', 'PublishRaytracingImage', 'PublishGLTF', "PublishVecto", "PublishRasterImage"]
    elif type_of_publish == "video":
        return ['PublishVideo']
    elif type_of_publish == "dsxm":
        return ['PublishDSXM']
    elif type_of_publish == "vecto":
        return ['PublishVecto']
    elif type_of_publish == "raster":
        return ['PublishRasterImage']
    elif type_of_publish == "raytracing":
        return ['PublishRaytracingImage']
    elif type_of_publish == "gltf":
        return ['PublishGLTF']

def time_to_publish(df_all, df_period, type_of_publish="all"):
    df_all = df_all[df_all["timestamp"] > datetime(2025, 9, 14).timestamp() * 1000]

    if df_all.empty or df_period.empty:
        return 0, pd.DataFrame()
    
    else:
        publish_labels = get_publish_labels(type_of_publish)
        exp_id_w_publish = df_period.loc[df_period["label"].isin(publish_labels), "expID"].unique()

         # Pré-calcul : permet d'aggréger 
        agg_all = df_all.groupby("expID")["timestamp"].agg(["min", "max"])
        min_period = df_period["timestamp"].min()
        max_period = df_period["timestamp"].max()

        exp_id_created_in_period = [
            exp_id for exp_id in exp_id_w_publish
            if exp_id in agg_all.index
            and (min_period < agg_all.loc[exp_id, "min"])
            and (max_period > agg_all.loc[exp_id, "min"])
        ]

        results = []
        for exp_id in exp_id_created_in_period:
            exp_data = df_all[df_all['expID'] == exp_id]
            exp_data = exp_data.sort_values('timestamp')

            publish_event = exp_data[exp_data['label'].isin(publish_labels)]

            if not publish_event.empty:
                publish_time = publish_event.iloc[0]['timestamp']

                # Trouver le timestamp de la première apparition de l'exp_id
                first_appearance_time = exp_data['timestamp'].min()

                # Calculer le time_to_publish (en secondes)
                time_diff_ms = publish_time - first_appearance_time
                time_diff_hours = round(time_diff_ms / (1000*60*60),2)

                results.append({
                    'type_of_publish': publish_event['label'].iloc[0],
                    'exp_id': exp_id,
                    'publish_time': publish_time,
                    'first_appearance_time': first_appearance_time,
                    'time_to_publish_hours': time_diff_hours
                })
        results_df = pd.DataFrame(results)
        # 4. Retourner un DataFrame avec les résultats
        if not results_df.empty:
            ttp_mean = round(results_df["time_to_publish_hours"].mean(), 2)
        else:
            ttp_mean = "No experience created"
        return ttp_mean, results_df

def time_to_publish_detailed(df_all, df_period):
    publish_types = {
        'PublishVideo': 'Video',
        'PublishDSXM': 'DSXM',
        'PublishRaytracingImage': 'Raytracing',
        'PublishGLTF': 'GLTF',
        "PublishVecto": "Vecto",
        "PublishRasterImage": "Raster"
    }
    
    df_ttp = time_to_publish(df_all, df_period)[1]
    if df_ttp.empty:
        return None
    df_ttp['type_of_publish'] = df_ttp['type_of_publish'].map(publish_types)

    counts = df_ttp.groupby("type_of_publish").size()
    df_ttp["count"] = df_ttp["type_of_publish"].map(
        lambda g: f"{g} (n={counts[g]})"
    )

    colors = ["red", "blue", "green", "orange", "purple", "brown"]  # couleurs des box
    fig = go.Figure()

    for i, g in enumerate(df_ttp["count"].unique()):
        y = df_ttp[df_ttp["count"]==g]["time_to_publish_hours"]
        fig.add_trace(go.Box(
            y=y,
            name=g,
            line=dict(color=colors[i]),          
        ))
    fig.update_yaxes(type="log", tickformat=".2f")
    fig.update_traces(boxpoints=False)
    fig.update_layout(showlegend=False)

    return fig
    


#TESTING THE FUNCTION
#df = pd.read_csv("../data/xH/final_dataset.csv")
#time_to_publish = time_to_publish(df, df)
#print(time_to_publish[1])
