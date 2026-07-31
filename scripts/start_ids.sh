#!/bin/bash
echo "🛡️ Démarrage du serveur IDS Cascade..."

# 1. Remonte à la racine du projet
cd "$(dirname "$0")/.."

# 2. Active l'environnement virtuel
source idsenv/bin/activate

# 3. Entre dans le dossier du code pour que les chemins relatifs des modèles fonctionnent
cd IDS_two_level

# 4. Lance le serveur
python ids_cascade.py