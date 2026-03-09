from datetime import datetime
import pandas as pd

def transfo_rate(df):
    nb_users = df['user.hash'].nunique()
    nb_users_with_publish = df[df['label'].str.contains('Publish')]['user.hash'].nunique()
    return round((nb_users_with_publish / nb_users) * 100, 1) if nb_users > 0 else 0
