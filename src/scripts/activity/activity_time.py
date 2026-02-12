from datetime import datetime
import pandas as pd

def time_to_publish(df):
    df = df[df["timestamp"] > datetime(2025, 9, 14).timestamp() * 1000]

    if df.empty:
        return "No data"
    
    else:
        results = []

        for exp_id in df['expID'].unique():
            exp_data = df[df['expID'] == exp_id]

            # Trouver le timestamp du premier "publish"
            publish_labels = ['PublishVideo', 'PublishDSXM', 'PublishRaytracingImage', 'PublishGLTF', "PublishVecto", "PublishRasterImage"]
            publish_event = exp_data[exp_data['label'].isin(publish_labels)]

            if not publish_event.empty:
                publish_time = publish_event.iloc[0]['timestamp']

                # Trouver le timestamp de la première apparition de l'exp_id
                first_appearance_time = exp_data['timestamp'].min()

                # Calculer le time_to_publish (en secondes)
                time_diff_ms = publish_time - first_appearance_time
                time_diff_hours = time_diff_ms / (1000*60*60)

                results.append({
                    'exp_id': exp_id,
                    'publish_time': publish_time,
                    'first_appearance_time': first_appearance_time,
                    'time_to_publish_days': time_diff_hours
                })
        results_df = pd.DataFrame(results)
        # 4. Retourner un DataFrame avec les résultats
        ttp_mean = round(results_df["time_to_publish_days"].mean(), 2)
        return f"{ttp_mean} hours"

"""TESTING THE FUNCTION
df = pd.read_csv("data/xH/final_dataset.csv")
time_to_publish = time_to_publish(df)
print(time_to_publish)
"""