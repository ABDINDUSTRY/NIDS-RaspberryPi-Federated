import socket
import json
import joblib
import pandas as pd
import numpy as np
import os

# PREPARATION

print("⏳ Chargement des cerveaux de l'IDS Hiérarchique...")

# --- Niveau 1 (Random Forest) ---
l1_path = os.path.join("level1_RandomForest")

model_l1 = joblib.load(os.path.join(l1_path, 'rf_level1_model.pkl'))
scaler_l1 = joblib.load(os.path.join(l1_path, 'scaler_level1.pkl'))
label_encoders_l1 = joblib.load(os.path.join(l1_path, 'label_encoders_level1.pkl'))

with open(os.path.join(l1_path, 'level1_metadata.json'), 'r') as f:
    meta_l1 = json.load(f)

cat_cols_l1 = meta_l1['categorical_features']
common_cats_l1 = meta_l1['common_categories']
cols_to_scale_l1 = meta_l1['cols_to_scale']
final_features_l1 = meta_l1['final_features']
optimal_threshold_l1 = meta_l1['optimal_threshold']


# --- Niveau 2 (XGBoost) ---
l2_path = os.path.join("level2_XGBoost")

model_l2 = joblib.load(os.path.join(l2_path, 'xgb_level2_model.pkl'))
preprocessor_l2 = joblib.load(os.path.join(l2_path, 'preprocessor_level2.pkl'))
ordinal_encoder_l2 = joblib.load(os.path.join(l2_path, 'ordinal_encoder_level2.pkl'))
le_l2 = joblib.load(os.path.join(l2_path, 'attack_label_encoder.pkl'))

with open(os.path.join(l2_path, 'level2_metadata.json'), 'r') as f:
    meta_l2 = json.load(f)

common_cats_l2 = meta_l2['common_categories']
cat_features_l2 = meta_l2['categorical_features']
num_features_l2 = meta_l2['numerical_features_after_corr_filter']
bin_features_l2 = meta_l2['binary_features']
feature_order_l2 = num_features_l2 + cat_features_l2 + bin_features_l2

print("✅ Modèles et artefacts chargés avec succès.")

# LANCEMENT DU SERVEUR

def start_hybrid_ids_server(host='0.0.0.0', port=5000):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # Option pour réutiliser le port immédiatement après un arrêt
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))
    server_socket.listen(5)
    print(f"\n🛡️  IDS HYBRIDE actif sur le port {port}. En attente de trafic...")

    while True:
        conn, addr = server_socket.accept()
        try:
            data = conn.recv(8192).decode('utf-8')
            if not data: continue
            
            paquet_raw = json.loads(data)
            df_paquet = pd.DataFrame([paquet_raw])

            # ÉTAPE 1 : FILTRAGE NIVEAU 1
            df_l1 = df_paquet.copy()
            
            # Gestion des catégories rares et encodage (Level 1)
            for col in cat_cols_l1:
                if col in df_l1.columns:
                    top_elements = common_cats_l1[col]
                    df_l1[col] = df_l1[col].apply(lambda x: x if x in top_elements else "others")
                    df_l1[col] = label_encoders_l1[col].transform(df_l1[col].astype(str))

            # Assurer la présence de toutes les colonnes finales requises
            for col in final_features_l1:
                if col not in df_l1.columns:
                    df_l1[col] = 0

            # Scaling numérique (Level 1)
            df_l1[cols_to_scale_l1] = scaler_l1.transform(df_l1[cols_to_scale_l1])

            # Ordonnancement final
            X_l1 = df_l1[final_features_l1]
            
            # Prédiction avec le seuil optimisé par la courbe ROC
            y_probs_l1 = model_l1.predict_proba(X_l1)[0, 1]
            verdict_l1 = 1 if y_probs_l1 >= optimal_threshold_l1 else 0

            if verdict_l1 == 0:
                print(f"[{addr[0]}] ✅ TRAFIC FIABLE")
            else:
                # ÉTAPE 2 : DETERMINATION DE L'ATTAQUE
                df_l2 = df_paquet.copy()
                
                # Nettoyage type 'clean_df'
                for col in ["sport", "dsport", "ct_ftp_cmd"]:
                    if col in df_l2.columns:
                        df_l2[col] = pd.to_numeric(df_l2[col], errors="coerce").fillna(0)

                # Assurer la présence des colonnes dans le bon ordre
                for col in feature_order_l2:
                    if col not in df_l2.columns:
                        df_l2[col] = 0
                        
                X_l2 = df_l2[feature_order_l2].copy()

                # Groupement des catégories rares (Level 2)
                for col in cat_features_l2:
                    common = set(common_cats_l2[col])
                    X_l2[col] = X_l2[col].astype(str).apply(lambda x: x if x in common else "OTHER")

                # Sécurité pour l'OrdinalEncoder : traiter les éventuels NaNs
                X_l2[cat_features_l2] = X_l2[cat_features_l2].fillna("MISSING")

                # Encodage Ordinal (Pré-requis avant le ColumnTransformer)
                X_l2[cat_features_l2] = ordinal_encoder_l2.transform(X_l2[cat_features_l2])

                # Transformation par le Preprocessor (Imputation + Scaling + OneHot)
                X_l2_proc = preprocessor_l2.transform(X_l2)
                
                # Prédiction
                y_probs_l2 = model_l2.predict_proba(X_l2_proc)[0]
                pred_l2_idx = np.argmax(y_probs_l2)
                nom_attaque = le_l2.inverse_transform([pred_l2_idx])[0]
                
                # Score de confiance
                conf = y_probs_l2[pred_l2_idx] * 100
                
                print(f"[{addr[0]}] 🔴 ALERTE : {nom_attaque.upper()} détecté ({conf:.2f}%)")

        except Exception as e:
            print(f"❌ Erreur : {e}")
        finally:
            conn.close()

if __name__ == "__main__":
    start_hybrid_ids_server()