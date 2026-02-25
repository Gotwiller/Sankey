from datetime import datetime, timedelta

def generate_time_ranges(date_debut, date_fin, delta_range_hours):
    # Supprimer les quotes si présentes
    date_debut = date_debut.strip("'")
    date_fin = date_fin.strip("'")

    # Convertir les dates en objets datetime
    debut = datetime.strptime(date_debut, "%Y-%m-%dT%H:%M:%S.%fZ")
    fin = datetime.strptime(date_fin, "%Y-%m-%dT%H:%M:%S.%fZ")

    # Initialiser la liste des plages
    time_value = []
    current = debut

    # Générer les plages horaires
    while current < fin:
        next_time = current + timedelta(hours=delta_range_hours)
        time_value.append((current, min(next_time, fin)))
        current = next_time

    # Formater les plages en chaînes "from:'...Z',to:'...Z'"
    formatted_ranges = [
        f"from:'{start.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]}Z',to:'{end.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3]}Z'"
        for start, end in time_value
    ]

    return formatted_ranges

def format_filename_from_range(range_str):
    # Extraire les dates
    start_str = range_str.split("from:")[1].split(",to:")[0].strip("' ")
    end_str = range_str.split("to:")[1].strip("' ")

    # Nettoyer et parser les dates
    start_str = start_str.replace("'", "").strip()
    end_str = end_str.replace("'", "").strip()

    # Ajouter '.000Z' si nécessaire
    if not start_str.endswith('Z'):
        start_str = start_str + '.000Z' if '.000' not in start_str else start_str + 'Z'
    if not end_str.endswith('Z'):
        end_str = end_str + '.000Z' if '.000' not in end_str else end_str + 'Z'

    # Parser les dates
    start = datetime.strptime(start_str, "%Y-%m-%dT%H:%M:%S.%fZ") + timedelta(hours=1)
    end = datetime.strptime(end_str, "%Y-%m-%dT%H:%M:%S.%fZ") + timedelta(hours=1)

    # Formater pour le nom de fichier (sans caractères interdits)
    start_formatted = start.strftime("%Y-%m-%d")
    end_formatted = end.strftime("%Y-%m-%d")

    # Construire le nom de fichier (sans 'from:', 'to:', ' ou :)
    filename = f"Data_{start_formatted}_{end_formatted}.csv"
    return filename

