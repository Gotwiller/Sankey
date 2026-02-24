from functions.download import download_data
from functions.csv_concat import csv_concat
from functions.cleaning import cleaning
from functions.merge_csv import merge_csv
from datetime import datetime, timedelta

if __name__ == "__main__":
    auto = False
    app = "xH"

    if auto == True:
        yesterday = datetime.now() - timedelta(days=1)
        today = datetime.now()
        
        (yesterday_day, yesterday_month, yesterday_year) = (yesterday.day, yesterday.month, yesterday.year)
        (today_day, today_month, today_year) = (today.day, today.month, today.year)

        yesterday_str = f"{yesterday_year}-{yesterday_month:02d}-{yesterday_day:02d}"
        today_str = f"{today_year}-{today_month:02d}-{today_day:02d}"

        liste_fichiers = download_data(app=app, date_min=yesterday_str, date_max=today_str)
        data_path =liste_fichiers[0]
    
    else:
        yesterday_str = "2026-02-08"
        today_str = "2026-02-23"

        liste_fichiers = download_data(app=app, date_min=yesterday_str, date_max=today_str)
        data_path = csv_concat(app, liste_fichiers)

    print(data_path)
    data_clean_path = cleaning(data_path)

    merge_csv(app, data_clean_path)








