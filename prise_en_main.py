#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ModelLab — prise en main du dataset.

Ce script charge les deux fichiers fournis et affiche ce qu'il faut regarder
avant de modéliser quoi que ce soit. Il ne nettoie rien, n'entraîne rien et ne
prend aucune décision à votre place : c'est le point de départ de votre carte
de données, pas un livrable.

Usage : python3 prise_en_main.py [chemin du dossier dataset]
"""
import sys
from pathlib import Path

import pandas as pd

DOSSIER = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "dataset"
CIBLE = "incident_30j"

pd.set_option("display.width", 160)
pd.set_option("display.max_columns", 40)

train = pd.read_csv(DOSSIER / "incidents_clients.csv")
score = pd.read_csv(DOSSIER / "clients_a_scorer.csv")

print(f"incidents_clients.csv : {train.shape[0]} lignes × {train.shape[1]} colonnes")
print(f"clients_a_scorer.csv  : {score.shape[0]} lignes × {score.shape[1]} colonnes")
print(f"colonnes absentes du jeu à scorer : {sorted(set(train.columns) - set(score.columns))}")

print("\n=== Cible ===")
print(train[CIBLE].value_counts(normalize=True).rename("proportion").round(3).to_string())

print("\n=== Types et valeurs manquantes ===")
resume = pd.DataFrame({
    "type": train.dtypes.astype(str),
    "manquants": train.isna().sum(),
    "manquants_%": (train.isna().mean() * 100).round(1),
    "valeurs_distinctes": train.nunique(),
})
print(resume.to_string())

print("\n=== Colonnes catégorielles : modalités observées ===")
for col in train.select_dtypes(include="object").columns:
    if train[col].nunique() <= 20:
        print(f"\n{col} :")
        print(train[col].value_counts(dropna=False).to_string())

print("\n=== Colonnes numériques : distribution ===")
print(train.select_dtypes(include="number").describe().T.round(2).to_string())

print("\n=== Lignes strictement dupliquées ===")
print(f"{train.duplicated().sum()} lignes en double (identifiants dupliqués : {train['client_id'].duplicated().sum()})")

print("\n=== Taux d'incident par segment ===")
print(train.groupby("segment")[CIBLE].agg(["count", "mean"]).round(3).to_string())

print("\n=== Ce que le jeu à scorer contient pour les colonnes sensibles ===")
for col in ("score_sante_compte", "geste_commercial_eur", "satisfaction_derniere_enquete"):
    if col in score.columns:
        print(f"{col:32s} manquants : {score[col].isna().mean():.0%}   "
              f"valeurs distinctes : {score[col].nunique()}")

print("\nProchaine étape : remplir la carte de données (gabarits/data-card.md) à partir de ce que vous venez de lire.")
