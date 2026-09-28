# Dossier de preuves : ModelLab

Ce document rassemble l'ensemble du projet pour un lecteur qui ne l'a pas suivi. Chaque affirmation renvoie vers le fichier qui la prouve.

## Le problème, en langage métier

Véloce Services veut savoir quels comptes clients vont ouvrir un incident critique dans les 30 prochains jours, pour les contacter avant que l'incident ne survienne. L'équipe support ne peut pas appeler tous les clients : un modèle peut l'aider à classer les comptes du plus au moins à risque et à décider par qui commencer. Le modèle aide à décider, il ne décide pas seul.

## La tâche, en langage ML

| | |
| --- | --- |
| Cible | `incident_30j` (1 = incident critique dans les 30 jours, 0 = pas d'incident) |
| Type de tâche | Classification binaire supervisée |
| Métrique principale | F1 sur la classe incident, avec priorité au rappel à F1 proche. Secondaire : AUC-PR (hasard = 0,141). AUC-ROC indicative seulement. |
| Pourquoi cette métrique | Avec 14,1 % d'incidents, l'exactitude est trompeuse : un modèle qui répond toujours "pas d'incident" atteint 86 % sans rien détecter. Le F1 empêche aussi l'excès inverse (alerter tout le monde donnerait un rappel de 100 % mais un F1 de 0,247). Le rappel est prioritaire car un incident raté coûte plus cher qu'une fausse alerte. |

Détail : `data-card.md`.

## Ce que dit la donnée

Carte de données complète : `data-card.md`. Décisions de préparation : `decision_log.md` et `splits_report.md`.

Les faits qui ont réellement pesé sur les choix :

- **Déséquilibre** : 14,1 % d'incidents. Il a imposé le choix du F1 et de l'AUC-PR, et l'usage de `class_weight="balanced"`.
- **Variables fuyantes ou inutilisables** : `score_sante_compte` est vide à 100 % et `geste_commercial_eur` n'a qu'une seule valeur dans le fichier à scorer. Ces informations n'existent pas au moment de prédire ; elles sont aussi suspectes par nature (un geste commercial arrive souvent après un incident). Elles sont exclues, ainsi que `client_id` (identifiant technique), `pays` et `date_observation` (une seule valeur).
- **Données sales** : 60 doublons stricts retirés avant le découpage ; codes de remplissage (`nb_utilisateurs = 99999`, `delai_reponse_moyen_h = -1`) convertis en valeurs manquantes ; régions et offres normalisées ; `jours_depuis_maj` construite à partir de dates aux formats mixtes.
- **Protocole anti-fuite** : découpage stratifié 70/15/15 (4 200 / 900 / 900) posé avant toute expérimentation ; imputation et encodage ajustés sur le train seul ; splits versionnés dans `outputs/splits/`.
- **Populations peu représentées parmi les incidents** : 7 % d'incidents chez les Particuliers contre 39 % chez les Grands comptes, 8 % sur la version 4.0 contre 25 % sur la 3.4. Ce déséquilibre explique les faiblesses du modèle (voir plus bas).

## Ce que vous avez essayé

Scores sur la validation (900 clients). VC = validation croisée stratifiée à 5 folds sur le train (moyenne ± écart-type). Journal complet : `experiment-log.md` et `metrics-matrix.csv`.

| Modèle | Score principal (F1 validation) | Écart à la baseline | Retenu ? |
| --- | --- | --- | --- |
| Baseline (`DummyClassifier`, toujours "pas d'incident") | 0,000 | référence | Non, sert de plancher |
| Régression logistique simple | 0,114 (rappel 6 %) | +0,114 | Non : ne détecte presque rien à cause du déséquilibre |
| Régression logistique `class_weight="balanced"` | 0,380 (rappel 65 %), VC 0,359 ± 0,028 | +0,380 | **Oui** : meilleur F1, meilleur rappel, stable |
| Random Forest `class_weight="balanced"` | 0,256 (rappel 20 %), VC 0,236 ± 0,025 | +0,256 | Non : plus complexe mais moins bon, rappel trop faible |

Un modèle plus complexe (Random Forest) n'a pas fait mieux que le modèle linéaire. Toutes les graines sont fixées à 42 et tous les modèles utilisent les mêmes splits.

## Le modèle retenu et ses limites

Carte de modèle complète : `model-card.md`.

Résultats finaux, le test ayant été regardé une seule fois (`evaluation.py`) :

| | Entraînement | Validation | Test |
| --- | --- | --- | --- |
| F1 | 0,373 | 0,380 | 0,393 |
| Rappel | 0,633 | 0,651 | 0,661 |
| Précision | 0,264 | 0,268 | 0,280 |
| AUC-PR (hasard 0,141) | 0,331 | 0,323 | 0,362 |

Les trois jeux donnent des scores proches : pas de surapprentissage.

**Ce qu'il ne sait pas faire** : c'est un modèle modeste. Il détecte deux incidents sur trois au prix d'environ 2,6 fausses alertes par incident détecté, et il rate surtout les incidents des petits clients discrets. Il n'a été validé que sur une extraction datée du 30/06/2026, avec un découpage aléatoire : rien ne garantit qu'il tienne dans le temps.

## Où il se trompe

Matrice de confusion sur le test : 557 vrais négatifs, 216 fausses alertes, 43 incidents ratés, 84 incidents détectés. Détail : `error-analysis.md` et `outputs/analyse_erreurs.txt`.

1. **La version logicielle 4.0 concentre les erreurs** : rappel de 0,27 (contre 0,89 sur la 3.4), et 22 des 43 incidents ratés.
2. **Les petits clients discrets sont mal détectés** : rappel de 0,39 pour les Particuliers (0,91 pour les ETI) et de 0,34 pour les clients avec 0 ou 1 ticket sur 90 jours (0,82 au-delà de 2). Le modèle a appris le profil dominant des incidents (gros comptes actifs, anciennes versions) et passe à côté de ceux qui n'y ressemblent pas.
3. **Ces segments se recouvrent probablement** : il s'agit sans doute d'un seul phénomène plutôt que de trois faiblesses indépendantes. C'est une hypothèse non vérifiée. Les écarts sur de petits segments (par exemple Grand Est, 11 incidents) sont du bruit et ne sont pas interprétés.

**Recommandation** : ne pas utiliser ce modèle seul pour les Particuliers, les TPE et la version 4.0, et suivre le rappel par segment en cas de déploiement.

## Prédictions livrées

| | |
| --- | --- |
| Fichier | `outputs/predictions.csv` |
| Colonnes | `client_id`, `proba_incident` |
| Nombre de lignes | 1 500 (toutes les lignes de `clients_a_scorer.csv`), aucune probabilité vide |
| Modèle utilisé | Régression logistique `class_weight="balanced"`, recalibrée par `CalibratedClassifierCV` (méthode sigmoïde, 5 folds), script `predire.py` |

Les probabilités brutes du modèle équilibré sont gonflées ; celles livrées ont été recalibrées. Vérification : probabilité moyenne sur les 1 500 clients = 0,139, contre un taux d'incident réel de 0,141. `predire.py` reconstruit la préparation des données ; le contrôle "train reconstruit identique à `X_train_final.csv`" renvoie `True`.

## Reproduire l'ensemble

```
AIL-MLN3/
├── dataset/                  # incidents_clients.csv, clients_a_scorer.csv, dictionnaire
├── requirements.txt          # versions figées (numpy 2.5.3, pandas 3.0.5, scikit-learn 1.9.0)
├── verif_doublon.py          # nettoyage, features, splits
├── baseline.py               # baseline et comparaison des modèles
├── evaluation.py             # métriques finales (validation puis test)
├── analyse_erreurs.py        # analyse par segments
├── predire.py                # calibration et predictions.csv
├── outputs/
│   ├── splits/               # X_train_final, X_val_final, X_test_final, y_train, y_val, y_test
│   ├── analyse_erreurs.txt
│   └── predictions.csv
├── data-card.md
├── decision_log.md
├── splits_report.md
├── experiment-log.md
├── metrics-matrix.csv
├── error-analysis.md
├── model-card.md
└── evidence-pack-ml.md
```

```
git clone <url du dépôt>
cd AIL-MLN3
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python verif_doublon.py
python baseline.py
python evaluation.py
python analyse_erreurs.py
python predire.py
```

Python 3.14, graines fixées à 42. La régression logistique se reproduit à l'identique ; un écart léger a été constaté par la professeure sur la Random Forest (modèle écarté), probablement dû à une version différente de scikit-learn. Il est documenté dans `experiment-log.md` et `metrics-matrix.csv`.

## Transparence sur l'usage de l'IA

- **Outil** : Claude (Anthropic), assistant conversationnel, tout au long du projet.
- **Étapes** : compréhension des notions (fuite de données, métriques, validation croisée, calibration) ; propositions de code pour la préparation, la baseline, l'évaluation, l'analyse d'erreurs et les prédictions ; mise en forme des documents à partir des gabarits ; analyse des retours de la professeure.
- **Ce que j'ai vérifié moi-même** : les choix de cadrage (cible, priorité au rappel) ; l'exécution de tous les scripts sur ma machine ; la correction du bug de reproductibilité sur `version_logicielle` et la fixation des versions ; la cohérence des résultats (F1 retrouvé sur la validation avant d'ouvrir le test, contrôle du train reconstruit, moyenne des probabilités calibrées) ; les décisions de retenir ou d'écarter. Tous les chiffres proviennent des sorties de mes scripts.
- **Données** : jeu fictif fourni par l'école, sans donnée personnelle réelle.

Détail dans `model-card.md`. Voir la [Charte IA - ETNA](https://pedagit.etna.io/meta/chartes-ia-etna).

## Ce que vous feriez avec une semaine de plus

1. **Ajuster le seuil de décision sur la validation.** Le seuil est resté à 0,5. Le faire varier permettrait de choisir consciemment l'équilibre entre incidents ratés et fausses alertes, en accord avec la capacité réelle de l'équipe support. C'est la piste la plus simple et la plus directement utile au métier.
2. **Traiter les petits clients discrets.** Vérifier d'abord si les segments faibles (version 4.0, Particuliers, 0 ou 1 ticket) sont bien un seul phénomène, puis tester sur la validation un modèle capable de capter des interactions (par exemple version logicielle et activité), ou un traitement dédié à la version 4.0.
3. **Renforcer la solidité du protocole.** Placer le `StandardScaler` dans un pipeline pour supprimer la fuite légère de la validation croisée, puis tester le modèle sur une période ultérieure (validation dans le temps) pour savoir s'il reste fiable au-delà de l'extraction du 30/06/2026.