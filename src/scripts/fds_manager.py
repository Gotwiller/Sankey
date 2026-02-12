from datetime import date, timedelta

fds_date_mapping = {
        "2025xFD01": (date(2025, 2, 15), date(2025, 4, 26)),
        "2025xFD02": (date(2025, 4, 26), date(2025, 7, 5)),
        "2025xFD03": (date(2025, 7, 5), date(2025, 9, 13)),
        "2025xFD04": (date(2025, 9, 13), date(2025, 11, 15)),
        "2026xMAJOR": (date(2025, 11, 15), date(2026, 2, 7)),
        "2026xFD01": (date(2026, 2, 7), date(2026, 4, 25)),
        "2026xFD02": (date(2026, 4, 25), date(2026, 7, 11)),
        "2026xFD03": (date(2026, 7, 11), date(2026, 9, 12)),
        "2026xFD04": (date(2026, 9, 12), date(2026, 11, 21)),
}

today = date.today()

def get_fds_list():
    filtered_mapping = {
        key: (start, end if end <= today or start > today else today)
        for key, (start, end) in fds_date_mapping.items()
        if start <= today
    }
    return list(filtered_mapping.keys())

def fds_to_dates(fds):
    return fds_date_mapping.get(fds, (today - timedelta(days=90), today))
