from functions.timerange_generator import format_filename_from_range 
 # Exemple d'utilisation
# Exemple d'utilisation
# Exemple d'utilisation
range_str = "from:'2026-01-01T00:00:00.000Z',to:'2026-01-02T00:00:00.000Z'"
filename = format_filename_from_range(range_str)
print(filename)  # Sortie : 2026-01-01T00:00__2026-01-02T00:00
