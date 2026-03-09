from datetime import datetime
import pandas as pd
import plotly.express as px

def time_to_publish(df, type_of_publish="all"):
    df = df[df["timestamp"] > datetime(2025, 9, 14).timestamp() * 1000]

    if df.empty:
        return 0, pd.DataFrame()
    
    else:
        results = []

        for exp_id in df['expID'].unique():
            exp_data = df[df['expID'] == exp_id]

            # Trouver le timestamp du premier "publish"
            if type_of_publish == "all":
                publish_labels = ['PublishVideo', 'PublishDSXM', 'PublishRaytracingImage', 'PublishGLTF', "PublishVecto", "PublishRasterImage"]
            elif type_of_publish == "video":
                publish_labels = ['PublishVideo']
            elif type_of_publish == "dsxm":
                publish_labels = ['PublishDSXM']
            elif type_of_publish == "vecto":
                publish_labels = ['PublishVecto']
            elif type_of_publish == "raster":
                publish_labels = ['PublishRasterImage']
            elif type_of_publish == "raytracing":
                publish_labels = ['PublishRaytracingImage']
            elif type_of_publish == "gltf":
                publish_labels = ['PublishGLTF']

            publish_event = exp_data[exp_data['label'].isin(publish_labels)]
            publish_event = publish_event.sort_values('timestamp')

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
        ttp_mean = round(results_df["time_to_publish_hours"].mean(), 2)
        return ttp_mean, results_df

def time_to_publish_detailed(df):
    publish_types = {
        'PublishVideo': 'Video',
        'PublishDSXM': 'DSXM',
        'PublishRaytracingImage': 'Raytracing',
        'PublishGLTF': 'GLTF',
        "PublishVecto": "Vecto",
        "PublishRasterImage": "Raster"
    }
    
    df_ttp = time_to_publish(df)[1]
    if df_ttp.empty:
        return 0
    df_ttp['type_of_publish'] = df_ttp['type_of_publish'].map(publish_types)
    fig = px.box(df_ttp, y="time_to_publish_hours", x = "type_of_publish", log_y=True,
                 labels={"time_to_publish_hours": "Time to Publish (hours)", "type_of_publish": "Type of Publish"})
    return fig
    


"""TESTING THE FUNCTION
df = pd.read_csv("data/xH/final_dataset.csv")
time_to_publish = time_to_publish(df)
print(time_to_publish)
"""