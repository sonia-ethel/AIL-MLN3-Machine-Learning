import pandas as pd

df = pd.read_csv("dataset/incidents_clients.csv")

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

df["version_logicielle"] = df["version_logicielle"].astype(str)
print(df["version_logicielle"].value_counts(dropna=False))

print(df["nb_utilisateurs"].value_counts().sort_index(ascending=False).head(10))

print((df["delai_reponse_moyen_h"] == -1).sum())

# nb_utilisateurs : 99999 est un code de remplissage, pas une vraie mesure
df["nb_utilisateurs"] = df["nb_utilisateurs"].replace(99999, pd.NA)

# delai_reponse_moyen_h : -1 est un code de remplissage, un délai ne peut pas être négatif
df["delai_reponse_moyen_h"] = df["delai_reponse_moyen_h"].replace(-1, pd.NA)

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