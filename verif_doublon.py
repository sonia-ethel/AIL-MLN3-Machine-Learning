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