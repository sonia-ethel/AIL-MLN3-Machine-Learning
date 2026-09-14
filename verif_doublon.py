import pandas as pd
import numpy as np  

df = pd.read_csv("dataset/incidents_clients.csv")

# Diagnostic temporaire, à retirer après vérification
print(df["version_logicielle"].isna().sum())
print(df["version_logicielle"].dtype)

# Vérifier si les doublons sont stricts (toutes colonnes identiques)
# ou juste des client_id répétés avec des valeurs différentes
doublons_id = df[df.duplicated(subset="client_id", keep=False)]
print(f"Lignes concernées par un client_id dupliqué : {len(doublons_id)}")

doublons_stricts = df[df.duplicated(keep=False)]
print(f"Lignes strictement identiques (toutes colonnes) : {len(doublons_stricts)}")

lignes_avant = len(df)

df = df.drop_duplicates(keep="first")

lignes_apres = len(df)
print(f"Lignes avant : {lignes_avant}")
print(f"Lignes après : {lignes_apres}")
print(f"Doublons supprimés : {lignes_avant - lignes_apres}")

df["version_logicielle"] = df["version_logicielle"].astype(str).where(df["version_logicielle"].notna())
print(df["version_logicielle"].apply(type).value_counts())
print(df["version_logicielle"].value_counts(dropna=False))

print(df["nb_utilisateurs"].value_counts().sort_index(ascending=False).head(10))

print((df["delai_reponse_moyen_h"] == -1).sum())

# nb_utilisateurs : 99999 est un code de remplissage, pas une vraie mesure
df["nb_utilisateurs"] = df["nb_utilisateurs"].replace(99999, np.nan)

# delai_reponse_moyen_h : -1 est un code de remplissage, un délai ne peut pas être négatif
df["delai_reponse_moyen_h"] = df["delai_reponse_moyen_h"].replace(-1, np.nan)
# Vérification
print("Valeurs manquantes après conversion :")
print(df[["nb_utilisateurs", "delai_reponse_moyen_h"]].isna().sum())

print(df["offre"].value_counts())
df["offre"] = df["offre"].str.lower()
print(df["offre"].value_counts())

print(df["region"].value_counts(dropna=False))

df["region"] = df["region"].replace({
    "IDF": "Île-de-France",
    "Ile-de-France": "Île-de-France",
})

print(df["region"].value_counts(dropna=False))

# Colonnes à exclure de l'entraînement (mais client_id sera conservé à part, pas supprimé)
colonnes_hors_perimetre = ["score_sante_compte", "geste_commercial_eur"]

df = df.drop(columns=colonnes_hors_perimetre)

print(df.columns.tolist())
print(f"Nombre de colonnes restantes : {df.shape[1]}")


identifiants = df["client_id"]
df = df.drop(columns=["client_id"])

print(f"Colonnes restantes : {df.shape[1]}")

from sklearn.model_selection import train_test_split

# Séparer les features (X) de la cible (y)
X = df.drop(columns=["incident_30j"])
y = df["incident_30j"]

# Étape 1 : séparer train (70%) du reste (30%)
X_train, X_temp, y_train, y_temp = train_test_split(
    X, y,
    test_size=0.30,
    stratify=y,
    random_state=42
)

# Étape 2 : couper le reste en validation (15%) et test (15%)
X_val, X_test, y_val, y_test = train_test_split(
    X_temp, y_temp,
    test_size=0.50,
    stratify=y_temp,
    random_state=42
)

# Vérification des tailles
print(f"Train : {len(X_train)} lignes")
print(f"Validation : {len(X_val)} lignes")
print(f"Test : {len(X_test)} lignes")

# Vérification de la distribution de la cible dans chaque morceau
print("\nTaux d'incidents par split :")
print(f"Train : {y_train.mean():.3f}")
print(f"Validation : {y_val.mean():.3f}")
print(f"Test : {y_test.mean():.3f}")

from sklearn.impute import SimpleImputer

# Imputation numérique : médiane, calculée sur train uniquement
numeric_cols = ["nb_utilisateurs", "delai_reponse_moyen_h", "satisfaction_derniere_enquete"]

imputer_num = SimpleImputer(strategy="median")
imputer_num.fit(X_train[numeric_cols])  # fit UNIQUEMENT sur train

X_train[numeric_cols] = imputer_num.transform(X_train[numeric_cols])
X_val[numeric_cols] = imputer_num.transform(X_val[numeric_cols])
X_test[numeric_cols] = imputer_num.transform(X_test[numeric_cols])

# Imputation catégorielle : mode, calculé sur train uniquement
categorical_cols = ["region", "version_logicielle"]

imputer_cat = SimpleImputer(strategy="most_frequent")
imputer_cat.fit(X_train[categorical_cols])  # fit UNIQUEMENT sur train

X_train[categorical_cols] = imputer_cat.transform(X_train[categorical_cols])
X_val[categorical_cols] = imputer_cat.transform(X_val[categorical_cols])
X_test[categorical_cols] = imputer_cat.transform(X_test[categorical_cols])

# Vérification : plus aucune valeur manquante
print("Valeurs manquantes restantes (train) :")
print(X_train.isna().sum().sum())
print("Valeurs manquantes restantes (val) :")
print(X_val.isna().sum().sum())
print("Valeurs manquantes restantes (test) :")
print(X_test.isna().sum().sum())

colonnes_sans_variation = ["pays", "date_observation"]

X_train = X_train.drop(columns=colonnes_sans_variation)
X_val = X_val.drop(columns=colonnes_sans_variation)
X_test = X_test.drop(columns=colonnes_sans_variation)

print(f"Colonnes restantes : {X_train.shape[1]}")


# Combien de formats différents cohabitent dans cette colonne ?
import re

formats_observes = X_train["date_derniere_maj"].astype(str).apply(
    lambda x: "YYYY-MM-DD" if re.match(r"^\d{4}-\d{2}-\d{2}$", x)
    else "DD/MM/YYYY" if re.match(r"^\d{2}/\d{2}/\d{4}$", x)
    else "autre"
)
print(formats_observes.value_counts())


date_reference = pd.Timestamp("2026-06-30")

for split in [X_train, X_val, X_test]:
    split["date_derniere_maj"] = pd.to_datetime(split["date_derniere_maj"], format="mixed", dayfirst=False)
    split["jours_depuis_maj"] = (date_reference - split["date_derniere_maj"]).dt.days
    split.drop(columns=["date_derniere_maj"], inplace=True)

print(X_train[["jours_depuis_maj"]].describe())

print((X_train["jours_depuis_maj"] < 0).sum())
print(X_train[X_train["jours_depuis_maj"] < 0]["jours_depuis_maj"].describe())

# Étape 1 : transformer les valeurs négatives en NaN, sur les 3 splits
for split in [X_train, X_val, X_test]:
    split["jours_depuis_maj"] = split["jours_depuis_maj"].where(split["jours_depuis_maj"] >= 0, np.nan)

# Étape 2 : calculer la médiane UNIQUEMENT sur le train (hors valeurs négatives, déjà en NaN)
mediane_jours = X_train["jours_depuis_maj"].median()
print(f"Médiane calculée sur train : {mediane_jours}")

# Étape 3 : appliquer cette médiane du train aux 3 splits
for split in [X_train, X_val, X_test]:
    split["jours_depuis_maj"] = split["jours_depuis_maj"].fillna(mediane_jours)

# Vérification
print(X_train["jours_depuis_maj"].describe())


from sklearn.preprocessing import OneHotEncoder

colonnes_categorielles = ["segment", "region", "canal_acquisition", "offre", "contrat_support", "version_logicielle"]

encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
encoder.fit(X_train[colonnes_categorielles])  # fit UNIQUEMENT sur train

# Transformer les 3 splits
X_train_encoded = encoder.transform(X_train[colonnes_categorielles])
X_val_encoded = encoder.transform(X_val[colonnes_categorielles])
X_test_encoded = encoder.transform(X_test[colonnes_categorielles])

print(f"Nombre de nouvelles colonnes après encodage : {X_train_encoded.shape[1]}")
print(encoder.get_feature_names_out(colonnes_categorielles))



colonnes_numeriques = ["anciennete_mois", "nb_utilisateurs", "montant_mensuel_eur",
                        "nb_tickets_90j", "nb_tickets_critiques_90j", "delai_reponse_moyen_h",
                        "taux_disponibilite_90j", "nb_incidents_reseau_90j",
                        "satisfaction_derniere_enquete", "jours_depuis_maj"]

noms_colonnes_encodees = encoder.get_feature_names_out(colonnes_categorielles)

def assembler(X_num, X_cat_encoded, index_original):
    df_num = X_num[colonnes_numeriques].reset_index(drop=True)
    df_cat = pd.DataFrame(X_cat_encoded, columns=noms_colonnes_encodees)
    return pd.concat([df_num, df_cat], axis=1)

# CE MORCEAU MANQUAIT :
X_train_final = assembler(X_train, X_train_encoded, X_train.index)
X_val_final = assembler(X_val, X_val_encoded, X_val.index)
X_test_final = assembler(X_test, X_test_encoded, X_test.index)

print(f"Shape final train : {X_train_final.shape}")
print(f"Shape final val : {X_val_final.shape}")
print(f"Shape final test : {X_test_final.shape}")

import os

os.makedirs("outputs/splits", exist_ok=True)

X_train_final.to_csv("outputs/splits/X_train_final.csv", index=False)
X_val_final.to_csv("outputs/splits/X_val_final.csv", index=False)
X_test_final.to_csv("outputs/splits/X_test_final.csv", index=False)
y_train.to_csv("outputs/splits/y_train.csv", index=False)
y_val.to_csv("outputs/splits/y_val.csv", index=False)
y_test.to_csv("outputs/splits/y_test.csv", index=False)

print("Fichiers sauvegardés dans outputs/splits/")