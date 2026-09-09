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