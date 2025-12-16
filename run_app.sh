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
LOCKFILE="$PROJECT_PATH/tmp/run_app.lock"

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
cd "/c/nginx"
./nginx &
source "$PROJECT_PATH/env/Scripts/activate"
#streamlit run "$PROJECT_PATH/src/Home.py" --server.port=8502 --server.headless=true
export STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION="false"
export STREAMLIT_SERVER_ENABLE_CORS="false"
streamlit run "$PROJECT_PATH/src/Home.py" --server.port=8502 --server.address=0.0.0.0 --server.headless=true

# Le lockfile sera automatiquement supprimé grâce au 'trap EXIT'
