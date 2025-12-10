from datetime import timedelta
import pandas as pd

def stickiness_average(df, periods ,period_days):
    # Convertir timestamp → datetime
    df["date"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True).dt.tz_convert("Europe/Paris")
    df["date_only"] = df["date"].dt.date
    # Exclure weekends
    df = df[df["date"].dt.weekday < 5]
    stickiness_list = []

    # Déterminer la date de fin : dernière date disponible
    end_date = df["date_only"].max()

    for i in range(periods):
        period_end = end_date - pd.Timedelta(days=i * period_days)
        period_start = period_end - pd.Timedelta(days=period_days - 1)

        df_period = df[(df["date_only"] >= period_start) & (df["date_only"] <= period_end)]

        if df_period.empty:
            continue

        # Nombre de jours actifs par utilisateur
        dau = df_period.groupby("date_only")["user.hash"].nunique()
        mau = df_period["user.hash"].nunique()
        stickiness = dau.mean() / mau * 100

        # Stickiness moyenne sur cette période
        stickiness_list.append(stickiness)

    if not stickiness_list:
        return 0.0

    # Moyenne sur toutes les périodes
    return round(sum(stickiness_list) / len(stickiness_list),1)
