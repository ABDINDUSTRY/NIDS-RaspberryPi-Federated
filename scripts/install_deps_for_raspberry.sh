#!/bin/bash
echo "🛠️ Installation des dépendances pour l'IDS..."
sudo apt-get update
sudo apt-get install -y python3-pip python3-dev libatlas-base-dev gfortran python3-venv

# Remonte à la racine du projet
cd "$(dirname "$0")/.."

echo "🐍 Création de l'environnement virtuel 'idsenv'..."
python3 -m venv idsenv
source idsenv/bin/activate

echo "📦 Installation des bibliothèques..."
pip install --upgrade pip
pip install pandas numpy scikit-learn joblib matplotlib seaborn xgboost flwr

echo "✅ Installation terminée !"