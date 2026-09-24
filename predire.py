import pandas as pd
import numpy as np
import re
import os
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.calibration import CalibratedClassifierCV

# ============================================================
# PARTIE 1 : reconstruire les objets ajustés sur le train
# (identique à verif_doublon.py, jamais sauvegardé)
# ============================================================

df = pd.read_csv("dataset/incidents_clients.csv")
df = df.drop_duplicates(keep="first")

df["version_logicielle"] = df["version_logicielle"].astype(str).where(df["version_logicielle"].notna())
df["nb_utilisateurs"] = df["nb_utilisateurs"].replace(99999, np.nan)
df["delai_reponse_moyen_h"] = df["delai_reponse_moyen_h"].replace(-1, np.nan)
df["offre"] = df["offre"].str.lower()
df["region"] = df["region"].replace({"IDF": "Île-de-France", "Ile-de-France": "Île-de-France"})

colonnes_hors_perimetre = ["score_sante_compte", "geste_commercial_eur"]
df = df.drop(columns=colonnes_hors_perimetre)

identifiants = df["client_id"]
df = df.drop(columns=["client_id"])

X = df.drop(columns=["incident_30j"])
y = df["incident_30j"]

# Même découpage que verif_doublon.py : on ne garde que X_train, y_train
X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.30, stratify=y, random_state=42)
X_val, X_test, y_val, y_temp2 = train_test_split(X_temp, y_temp, test_size=0.50, stratify=y_temp, random_state=42)

print(f"Contrôle : X_train doit faire 4200 lignes -> {len(X_train)} lignes")

# Imputation numérique : médiane, ajustée sur train
numeric_cols = ["nb_utilisateurs", "delai_reponse_moyen_h", "satisfaction_derniere_enquete"]
imputer_num = SimpleImputer(strategy="median")
imputer_num.fit(X_train[numeric_cols])
X_train[numeric_cols] = imputer_num.transform(X_train[numeric_cols])

# Imputation catégorielle : mode, ajusté sur train
categorical_cols = ["region", "version_logicielle"]
imputer_cat = SimpleImputer(strategy="most_frequent")
imputer_cat.fit(X_train[categorical_cols])
X_train[categorical_cols] = imputer_cat.transform(X_train[categorical_cols])

colonnes_sans_variation = ["pays", "date_observation"]
X_train = X_train.drop(columns=colonnes_sans_variation)

date_reference = pd.Timestamp("2026-06-30")
X_train["date_derniere_maj"] = pd.to_datetime(X_train["date_derniere_maj"], format="mixed", dayfirst=False)
X_train["jours_depuis_maj"] = (date_reference - X_train["date_derniere_maj"]).dt.days
X_train.drop(columns=["date_derniere_maj"], inplace=True)
X_train["jours_depuis_maj"] = X_train["jours_depuis_maj"].where(X_train["jours_depuis_maj"] >= 0, np.nan)
mediane_jours = X_train["jours_depuis_maj"].median()
X_train["jours_depuis_maj"] = X_train["jours_depuis_maj"].fillna(mediane_jours)

colonnes_categorielles = ["segment", "region", "canal_acquisition", "offre", "contrat_support", "version_logicielle"]
encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
encoder.fit(X_train[colonnes_categorielles])
X_train_encoded = encoder.transform(X_train[colonnes_categorielles])

colonnes_numeriques = ["anciennete_mois", "nb_utilisateurs", "montant_mensuel_eur",
                        "nb_tickets_90j", "nb_tickets_critiques_90j", "delai_reponse_moyen_h",
                        "taux_disponibilite_90j", "nb_incidents_reseau_90j",
                        "satisfaction_derniere_enquete", "jours_depuis_maj"]
noms_colonnes_encodees = encoder.get_feature_names_out(colonnes_categorielles)


def assembler(X_num, X_cat_encoded):
    df_num = X_num[colonnes_numeriques].reset_index(drop=True)
    df_cat = pd.DataFrame(X_cat_encoded, columns=noms_colonnes_encodees)
    return pd.concat([df_num, df_cat], axis=1)


X_train_final = assembler(X_train, X_train_encoded)
print(f"Contrôle : X_train_final doit faire 42 colonnes -> {X_train_final.shape[1]} colonnes")

# Comparaison avec le fichier déjà sauvegardé, pour vérifier qu'on retombe bien pareil
X_train_reference = pd.read_csv("outputs/splits/X_train_final.csv")
identique = X_train_final.round(6).equals(X_train_reference.round(6))
print(f"Contrôle : X_train_final reconstruit == outputs/splits/X_train_final.csv -> {identique}")

# Scaler et modèle calibré, ajustés sur train
scaler = StandardScaler().fit(X_train_final)
X_train_s = scaler.transform(X_train_final)

modele_calibre = CalibratedClassifierCV(
    estimator=LogisticRegression(max_iter=1000, random_state=42, class_weight="balanced"),
    method="sigmoid",
    cv=5,
)
modele_calibre.fit(X_train_s, y_train)

print("Objets reconstruits : imputers, encoder, scaler, modèle calibré. Prêt pour le fichier à scorer.")

# ============================================================
# PARTIE 2 : appliquer le même traitement à clients_a_scorer.csv
# ============================================================

df_scorer = pd.read_csv("dataset/clients_a_scorer.csv")
print(f"\nClients à scorer : {len(df_scorer)} lignes")

doublons = df_scorer[df_scorer.duplicated(subset="client_id", keep=False)]
if len(doublons) > 0:
    print(f"ATTENTION : {len(doublons)} lignes avec un client_id dupliqué, à vérifier avant de continuer.")
else:
    print("Aucun client_id dupliqué.")

df_scorer["version_logicielle"] = df_scorer["version_logicielle"].astype(str).where(df_scorer["version_logicielle"].notna())
df_scorer["nb_utilisateurs"] = df_scorer["nb_utilisateurs"].replace(99999, np.nan)
df_scorer["delai_reponse_moyen_h"] = df_scorer["delai_reponse_moyen_h"].replace(-1, np.nan)
df_scorer["offre"] = df_scorer["offre"].str.lower()
df_scorer["region"] = df_scorer["region"].replace({"IDF": "Île-de-France", "Ile-de-France": "Île-de-France"})

df_scorer = df_scorer.drop(columns=colonnes_hors_perimetre)

identifiants_scorer = df_scorer["client_id"]
X_scorer = df_scorer.drop(columns=["client_id"])

# Imputation avec les objets ajustés sur le TRAIN (jamais réajustés ici)
X_scorer[numeric_cols] = imputer_num.transform(X_scorer[numeric_cols])
X_scorer[categorical_cols] = imputer_cat.transform(X_scorer[categorical_cols])

X_scorer = X_scorer.drop(columns=colonnes_sans_variation)

X_scorer["date_derniere_maj"] = pd.to_datetime(X_scorer["date_derniere_maj"], format="mixed", dayfirst=False)
X_scorer["jours_depuis_maj"] = (date_reference - X_scorer["date_derniere_maj"]).dt.days
X_scorer.drop(columns=["date_derniere_maj"], inplace=True)
X_scorer["jours_depuis_maj"] = X_scorer["jours_depuis_maj"].where(X_scorer["jours_depuis_maj"] >= 0, np.nan)
X_scorer["jours_depuis_maj"] = X_scorer["jours_depuis_maj"].fillna(mediane_jours)  # médiane du TRAIN

X_scorer_encoded = encoder.transform(X_scorer[colonnes_categorielles])  # encoder du TRAIN
X_scorer_final = assembler(X_scorer, X_scorer_encoded)

print(f"Contrôle : X_scorer_final doit avoir les mêmes {X_train_final.shape[1]} colonnes -> {X_scorer_final.shape[1]} colonnes")
print(f"Contrôle : mêmes noms de colonnes, dans le même ordre -> {list(X_scorer_final.columns) == list(X_train_final.columns)}")

# ============================================================
# PARTIE 3 : prédire et écrire predictions.csv
# ============================================================

X_scorer_s = scaler.transform(X_scorer_final)
proba_incident = modele_calibre.predict_proba(X_scorer_s)[:, 1]

predictions = pd.DataFrame({
    "client_id": identifiants_scorer.values,
    "proba_incident": proba_incident,
})

os.makedirs("outputs", exist_ok=True)
predictions.to_csv("outputs/predictions.csv", index=False)

print(f"\npredictions.csv écrit : {len(predictions)} lignes")
print(predictions.describe())
print(predictions.head())