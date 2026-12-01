# ModelLab — Scoring d'incidents clients

Projet ETNA (module AIL-MLN3) : à partir de données clients réelles (anonymisées), prédire la probabilité qu'un compte connaisse un incident, pour aider à prioriser les interventions du support.

## Démarche

1. **Audit et nettoyage** (`reprise_donnees/decision_log.md`) : suppression de 60 lignes strictement dupliquées, correction de deux codes de remplissage déguisés en valeurs réelles (`99999` et `-1` traités comme valeurs manquantes), uniformisation des graphies incohérentes (`offre`, `région`), suppression de deux colonnes hors périmètre et de deux colonnes sans variance.
2. **Split train / validation / test** stratifié (70/15/15), posé avant tout traitement et avec une graine aléatoire fixée, pour ne jamais apprendre sur les données d'évaluation.
3. **Feature engineering** : transformation d'une date brute en nombre de jours écoulés (`jours_depuis_maj`), encodage one-hot des variables catégorielles (calculé sur le train uniquement puis appliqué aux autres splits).
4. **Modélisation** (`baseline.py`, `predire.py`) : comparaison d'une baseline (`DummyClassifier`), d'une régression logistique et d'une forêt aléatoire, avec validation croisée stratifiée, puis calibration des probabilités pour que le score produit soit directement utilisable comme un vrai niveau de risque.
5. **Évaluation et analyse d'erreurs** (`evaluation.py`, `analyse_erreurs.py`) : métriques détaillées par segment de clientèle et étude des faux négatifs (incidents non détectés), pour comprendre les limites réelles du modèle plutôt que se contenter d'un score global.

## Lancer le projet

```bash
python3 -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt

python3 prise_en_main.py        # premier contact avec les données
python3 baseline.py             # comparaison des modèles
python3 predire.py              # entraînement + prédictions
python3 evaluation.py           # métriques détaillées
python3 analyse_erreurs.py      # analyse des erreurs
```

Résultat livré : `outputs/predictions.csv` (colonnes `client_id`, `proba_incident`).

## Structure

```
AIL-MLN3/
├── dataset/              # CSV fournis (incidents_clients.csv, clients_a_scorer.csv)
├── reprise_donnees/       # journal de nettoyage et rapport de splits
├── outputs/               # prédictions, analyse d'erreurs, splits exportés
├── gabarits/              # cartes de données, journal d'expériences
├── baseline.py, predire.py, evaluation.py, analyse_erreurs.py, verif_doublon.py
└── requirements.txt
```

## Outils

Python, pandas, numpy, scikit-learn, matplotlib.

## 🔗 Perspective Embarqué & Robotique

Un modèle de scoring comme celui-ci n'a rien d'embarqué en soi, mais la démarche est directement transposable : en robotique et en edge computing, un modèle doit souvent tourner sur une carte avec peu de mémoire et de calcul, sans jamais revoir les données sur lesquelles il a été entraîné. La discipline appliquée ici — figer un split avant tout traitement, calibrer les probabilités, ne jamais réapprendre sur les données de test — est la même qui permet de garantir qu'un modèle embarqué sur un robot se comportera de façon fiable face à des données qu'il n'a jamais vues, par exemple pour décider en temps réel d'arrêter un bras robotisé ou de déclencher une alerte capteur. C'est aussi une première étape naturelle avant de s'intéresser à des modèles plus légers (arbres, régressions) adaptés aux contraintes de calcul d'un système embarqué.
