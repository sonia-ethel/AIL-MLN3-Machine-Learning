# Journal d'expérimentation — ModelLab

Une entrée par expérience lancée, y compris celles qui ont échoué : ce sont souvent les plus instructives. Le journal se tient **au fil de l'eau**, pas reconstitué la veille du rendu, un journal reconstitué se voit.

## Protocole commun

Ce qui ne change pas d'une expérience à l'autre. Sans cela, deux résultats ne sont pas comparables.

| | |
| --- | --- |
| Métrique principale | F1-score (priorité au rappel) |
| Métriques secondaires suivies | AUC-PR (référence), AUC-ROC (indicative, à interpréter avec prudence vu le déséquilibre de classes) |
| Schéma de validation | Split unique (train/val/test 70/15/15, `random_state=42`) pour un premier score rapide, confirmé ensuite par validation croisée stratifiée à 5 folds sur le train (`StratifiedKFold`, `shuffle=True`, `random_state=42`) |
| Graine aléatoire | 42, fixée partout (split, modèles, cross-validation) |
| Jeu d'évaluation | Validation (900 lignes) pour toutes les expériences ci-dessous. Le jeu de test (900 lignes) reste intouché jusqu'à l'évaluation finale du modèle retenu |


"Résultats de la Random Forest reproduits de façon stable sur ma machine (numpy 2.5.3, pandas 3.0.5, scikit-learn 1.9.0). Un léger écart peut apparaître avec une autre version de scikit-learn ou un ordre de colonnes différent."


## Baseline

La baseline est le point de comparaison de tout le reste. Elle doit être simple et honnête : classe majoritaire, règle métier évidente, ou modèle linéaire sans réglage.

| | |
| --- | --- |
| Nature de la baseline | `DummyClassifier(strategy="most_frequent")`, prédit toujours "pas d'incident" (classe majoritaire, 85,9%) |
| Score sur la métrique principale | F1 = 0,000 (accuracy = 0,86, mais rappel = 0% sur les incidents) |
| Ce qu'elle établit | Le plancher absolu à dépasser. Montre aussi pourquoi l'accuracy seule est trompeuse ici : un score d'accuracy élevé (86%) peut cacher un modèle totalement inutile pour détecter des incidents |

Un modèle qui ne bat pas franchement cette ligne ne vaut pas sa complexité.

## Expériences

| # | Date | Modèle et hyperparamètres | Features | Score principal | Écart à la baseline | Ce que j'en retiens |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-09-17 | Logistic Regression, `max_iter=1000`, features scalées (`StandardScaler` fit sur train) | 42 colonnes (10 numériques scalées + 32 encodées) | F1 = 0,114 (rappel 6%, précision 57%) | +0,114 | Convergence non atteinte avant scaling (`ConvergenceWarning`), résolue par le `StandardScaler`. Malgré la résolution du warning, le score final reste quasi identique. Le modèle reste très proche de la baseline en pratique : sans rééquilibrage des classes, il penche fortement vers "pas d'incident", comme le Dummy |
| 2 | 2026-09-17 | Logistic Regression, `max_iter=1000`, `class_weight="balanced"`, features scalées | Idem | F1 = 0,380 (rappel 65%, précision 27%) | +0,380 | Le rééquilibrage des classes change radicalement le comportement du modèle : le rappel passe de 6% à 65%, au prix d'une précision qui chute (57% → 27%, plus de fausses alertes). Net gain de F1, cohérent avec la priorité métier donnée au rappel |
| 3 | 2026-09-17 | Random Forest, `class_weight="balanced"`, hyperparamètres par défaut, pas de scaling (non nécessaire pour ce type de modèle) | 42 colonnes (non scalées) | F1 = 0,256 (rappel 20%, précision 36%) | +0,256 | Meilleure accuracy (84% vs 70% pour la LR balanced) mais rappel bien plus faible (20% vs 65%). Confirme le même piège que la baseline : un score global flatteur peut masquer une mauvaise détection de la classe minoritaire. Moins bon choix que la LR balanced au regard de la priorité métier |
| 4 | 2026-09-17 | Validation croisée (5 folds stratifiés) sur l'expérience 2, Logistic Regression balanced | Idem exp. 2 | F1 moyen = 0,359, écart-type = 0,028 | +0,359 | Score stable sur les 5 folds (écart-type faible, moins de 8% de variation relative), confirme que le score de 0,380 obtenu sur le split unique n'est pas un coup de chance lié au découpage |
| 5 | 2026-09-17 | Validation croisée (5 folds stratifiés) sur l'expérience 3, Random Forest balanced | Idem exp. 3 | F1 moyen = 0,236, écart-type = 0,025 | +0,236 | Confirme, sur plusieurs découpages, que le Random Forest reste en dessous de la Logistic Regression balanced. Score également stable, mais plus faible |

Dans la dernière colonne, on attend une observation, pas un commentaire d'humeur : « le gain vient des variables de tickets, pas du modèle », « le score s'effondre sur le segment PME », « surapprentissage visible dès l'époque 4 ».

## Modèle retenu

| | |
| --- | --- |
| Expérience retenue | Expérience 2 / 4 : Logistic Regression, `class_weight="balanced"`, features scalées (F1 moyen en CV = 0,359) |
| Pourquoi celle-là | Meilleur F1-score des quatre configurations testées, sur split unique comme en validation croisée. Meilleur rappel (65%), directement aligné avec la priorité métier de Véloce Services (rater un vrai incident coûte plus cher qu'une fausse alerte). Score stable (écart-type faible en CV), donc fiable |
| Ce qu'on abandonne en la choisissant | Une précision plus faible (27%), donc davantage de fausses alertes à gérer côté support client. On abandonne aussi la meilleure accuracy globale du Random Forest (84%), jugée moins pertinente ici puisqu'elle masque une mauvaise détection des incidents |

Le meilleur score ne suffit pas comme justification. Un écart de deux points qui coûte dix fois le temps d'entraînement et devient inexplicable au métier peut être un mauvais choix.

## Ce que je n'ai pas eu le temps d'essayer

- Random Forest avec réglage des hyperparamètres (`n_estimators`, `max_depth`...), testé ici uniquement avec les valeurs par défaut. Un réglage plus poussé pourrait changer la comparaison avec la Logistic Regression.
- D'autres modèles classiques évoqués dans le cours (arbre de décision seul, par exemple) non testés faute de temps à ce stade.
- Un seuil de décision différent de 0,5 pour la Logistic Regression (ajuster le seuil de classification pourrait offrir un meilleur compromis précision/rappel que celui obtenu par défaut avec `class_weight="balanced"`).

Écart de reproductibilité signalé sur la Random Forest (F1 = 0,256, moyenne CV = 0,236) : confirmé non lié aux données (outputs/splits/ versionné sur Git, identique des deux côtés) ni à un défaut de graine (random_state=42 présent, résultats stables sur deux exécutions locales successives). Cause probable : une version de scikit-learn différente entre les deux environnements. Contrairement à la régression logistique, qui résout un calcul déterministe, une forêt aléatoire peut départager différemment des candidats de coupe à égalité selon la version de la bibliothèque, même à données et graine identiques. Modèle de toute façon écarté pour rappel insuffisant (0,20 contre 0,65) : cet écart ne remet pas en cause le choix du modèle retenu.