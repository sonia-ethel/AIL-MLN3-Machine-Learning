# Splits Report — ModelLab / Véloce Services

## Méthode

**Type de split** : aléatoire stratifié (pas de split chronologique).

**Justification** : la colonne `date_observation` contient une unique date (30/06/2026) sur les 6000 lignes du dataset nettoyé. Aucune variation temporelle n'est disponible pour justifier un découpage chronologique.

**Stratification** : `stratify=y` utilisé aux deux étapes du split, pour préserver la proportion de la cible (`incident_30j`, 14,1 % de positifs) dans chaque sous-ensemble.

**Reproductibilité** : `random_state=42` fixé sur les deux appels à `train_test_split`.

**Implémentation** : deux appels successifs de `train_test_split` (scikit-learn), qui ne découpe qu'en deux parts à la fois :
1. Train (70 %) vs reste (30 %)
2. Reste divisé en Validation (15 %) et Test (15 %)

## Proportions et tailles

| Fraction | Lignes | Part | Taux d'incidents (cible = 1) |
| --- | --- | --- | --- |
| Train | 4200 | 70,0 % | 14,1 % |
| Validation | 900 | 15,0 % | 14,0 % |
| Test | 900 | 15,0 % | 14,1 % |
| **Total** | **6000** | **100 %** | **14,1 %** |

Écart maximal observé entre splits : 0,1 point de pourcentage (seuil de vigilance usuel : 2 points). Le split est jugé stable et représentatif.

## Point de vigilance

- Le split est réalisé sur le dataset déjà nettoyé (doublons supprimés, types corrigés, codes de remplissage convertis en NaN, graphies normalisées, variables hors périmètre exclues, `client_id` séparé).
- Aucun prétraitement statistique (imputation, encodage, normalisation) n'a été appliqué avant le split : ces étapes seront calculées sur `X_train` uniquement, puis appliquées à `X_val` et `X_test` sans recalcul, afin d'éviter toute fuite de données.
- Le jeu de test ne doit être évalué qu'une seule fois, à la toute fin du projet, pour le choix du modèle final.

## Limite explicite

L'absence de variation temporelle dans le dataset d'entraînement (une seule date d'observation) signifie que ce split ne permet pas de vérifier la stabilité du modèle dans le temps. Rien ne garantit que les mêmes performances se maintiennent à une autre période de l'année (risque de dérive saisonnière), un point déjà noté comme limite dans la Data Card.

## Mise à jour post-feature engineering

Après la création de `jours_depuis_maj` et l'encodage catégoriel, le jeu de features final compte **42 colonnes** (contre 19 juste après le split initial), réparties en 10 variables numériques et 32 variables catégorielles encodées en One-Hot.

**Rappel important** : toutes les transformations réalisées après le split (imputation, feature engineering, encodage) ont été calculées exclusivement sur `X_train`, puis appliquées telles quelles à `X_val` et `X_test`, sans aucun recalcul. Le split lui-même (tailles et distribution de la cible par fraction) n'a pas changé depuis sa création initiale.

**Fichiers finaux exportés** : `outputs/splits/X_train_final.csv`, `X_val_final.csv`, `X_test_final.csv`, `y_train.csv`, `y_val.csv`, `y_test.csv`.