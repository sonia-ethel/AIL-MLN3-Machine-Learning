# ModelLab — starter

Ce dossier vous fait démarrer en dix minutes. Il ne contient ni pipeline ni modèle : la démarche est le travail attendu.

## Installation

```bash
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

Les versions indiquées dans `requirements.txt` sont des minimums. Figez celles que vous utilisez réellement (`pip freeze > requirements.lock`) : c'est une des conditions de la reproductibilité de votre dossier.

## Premier contact avec les données

```bash
python3 prise_en_main.py
```

Le script lit `dataset/incidents_clients.csv` et `dataset/clients_a_scorer.csv` et affiche types, valeurs manquantes, modalités, distributions, doublons et taux d'incident par segment. Lisez la sortie en entier avant d'écrire une ligne de modèle, puis reportez vos constats dans la carte de données (`gabarits/data-card.md`, fourni avec le sujet).

Le dictionnaire des variables est dans `dataset/dictionnaire-donnees.md`. Il décrit ce que chaque colonne est censée contenir, pas ce qu'elle contient.

## Ce qu'on attend de votre organisation

Notebook ou scripts, à votre convenance, à trois conditions :

- une commande documentée rejoue tout de bout en bout (`python3 pipeline.py` ou `jupyter nbconvert --execute …`) ;
- les graines aléatoires sont fixées et visibles ;
- les splits sont posés **avant** le feature engineering et ne bougent plus.

Une arborescence qui fonctionne bien :

```
modellab/
├── data/            # les CSV fournis, jamais modifiés à la main
├── notebooks/       # exploration, une trace par étape
├── src/             # préparation, entraînement, évaluation
├── outputs/         # métriques, figures, predictions.csv
├── requirements.txt
└── README.md        # commandes de lancement, décisions, limites
```

## Le fichier de prédictions

Le jeu `clients_a_scorer.csv` n'a pas de cible. Vous produisez `outputs/predictions.csv` avec les colonnes `client_id` et `proba_incident`, une ligne par compte. Ce fichier fait partie du dossier de preuves : c'est sur lui qu'on vérifie que votre modèle tient quand il ne voit plus que ce qui est connu au moment de décider.
