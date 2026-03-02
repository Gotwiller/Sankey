#!/bin/bash
cd "$(dirname "$0")" || exit 1


LOG_DIR="/c/Analytics/App/dashboard_streamlit/extract_auto/logs"
mkdir -p "$LOG_DIR"

YESTERDAY=$(date -d "yesterday" +"%Y-%m-%d")
LOG_FILE="$LOG_DIR/$YESTERDAY.log"

# Capture tout (stdout + stderr) et affiche aussi dans le terminal
exec > >(tee -a "$LOG_FILE") 2>&1

echo "===== Nouvelle exécution $(date) ====="

# 1. Récupération de la variable d'environnement
#!/bin/bash
if [ -f ".env" ]; then
    export $(grep -v '^#' .env | xargs -d '\n')
else
    echo "ERREUR : Fichier .env introuvable."
    exit 1
fi

# 2. Vérifier que PROJECT_PATH est défini
if [ -z "$PROJECT_PATH" ]; then
    echo "ERREUR : PROJECT_PATH n'est pas défini dans .env."
    exit 1
fi

# 3. Définir le chemin du lockfile
LOCKFILE="$PROJECT_PATH/tmp/pipeline_extract.lock"

# 4. Vérifier si le lockfile existe déjà
if [ -f "$LOCKFILE" ]; then
    echo "ERREUR : Une instance du script est déjà en cours. Arrêt."
    exit 1
fi

# 5. Créer le lockfile (utilisation de 'touch' ou redirection)
touch "$LOCKFILE"
echo "Lockfile créé. Début de l'exécution du script."

# 6. Piège pour supprimer le lockfile à la sortie (même en cas d'erreur)
trap 'rm -f "$LOCKFILE"; echo "Lockfile supprimé. Fin du script."' EXIT

# --- CODE ---
source "$PROJECT_PATH/env/Scripts/activate"
python "$PROJECT_PATH/extract_auto/main.py"

# Le lockfile sera automatiquement supprimé grâce au 'trap EXIT'
