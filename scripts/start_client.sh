#!/bin/bash
echo "📡 Démarrage du simulateur de trafic client..."

# 1. Remonte à la racine du projet
cd "$(dirname "$0")/.."

# 2. Active l'environnement virtuel
source idsenv/bin/activate

# 3. Entre dans le dossier du code
cd IDS_two_level

# 4. Lance le simulateur
python client_simulator.py