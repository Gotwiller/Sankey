### Extraction des données
timerange = 30  # days
delta_range = 6  # hours
total_hours = timerange * 24
time_value = []

for start_hour in range(total_hours, 0, -delta_range):
    end_hour = start_hour - delta_range
    # Si end_hour est négatif, on le ramène à 0 (pour éviter "now-0h")
    end_hour = max(end_hour, 0)

    # Construire la plage horaire
    start = f"now-{start_hour}h"
    end = f"now-{end_hour}h" if end_hour > 0 else "now"

    time_value.append(f"from:{start},to:{end}")

# Afficher le résultat
for item in time_value:
    print(item)
