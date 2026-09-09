# Decision Log — Reprise de données ModelLab

Ce journal trace, dans l'ordre chronologique, chaque décision de nettoyage appliquée à `incidents_clients.csv`, avec sa justification.

## Doublons

**Décision** : suppression de 60 lignes strictement dupliquées (120 lignes concernées avant suppression, soit 60 paires).

**Vérification effectuée** : comparaison entre le nombre de lignes ayant un `client_id` dupliqué (120) et le nombre de lignes strictement identiques sur toutes les colonnes (120). Les deux chiffres correspondent exactement, confirmant qu'il s'agit d'une erreur d'extraction (doublons stricts), pas de plusieurs observations légitimes du même client à des dates différentes.

**Méthode** : `df.drop_duplicates(keep="first")`, la première occurrence de chaque paire est conservée (les deux étant strictement identiques, ce choix est arbitraire et sans impact).

**Résultat** : 6 060 lignes → 6 000 lignes.

---

## Type de `version_logicielle`

**Décision** : conversion du type de `float64` vers texte/catégorie (`astype(str)`).

**Justification** : les valeurs ("3.2", "3.4", "4.0", "4.1") sont des étiquettes de version, pas une échelle numérique continue. Les traiter comme des nombres aurait laissé le modèle supposer une distance mathématique inexistante entre les versions.

**Résultat** : 4 catégories confirmées (4.0 : 2210, 3.4 : 1441, 4.1 : 1333, 3.2 : 716) + 300 valeurs manquantes (5,0 %, cohérent avec l'audit initial).

## Code de remplissage sur `nb_utilisateurs`

**Décision** : remplacement de la valeur 99999 par une valeur manquante (`NaN`).

**Justification** : 21 lignes exactement à 99999, alors que la valeur suivante la plus élevée est 4983. Écart trop important et valeur trop ronde pour être une vraie mesure : code de remplissage technique ("non renseigné"), pas une observation réelle.

**Résultat** : 21 nouvelles valeurs manquantes sur `nb_utilisateurs`.

## Code de remplissage sur `delai_reponse_moyen_h`

**Décision** : remplacement de la valeur -1 par une valeur manquante (`NaN`).

**Justification** : 43 lignes à -1. Un délai de réponse ne peut pas être négatif dans la réalité, donc -1 est un code de remplissage, pas une mesure valide.

**Résultat** : le nombre de valeurs manquantes sur cette colonne passe à 1114 (manquants déjà connus + 43 nouveaux, ajusté après suppression des doublons).

## Normalisation des graphies sur `offre`

**Décision** : uniformisation de la casse via `str.lower()`.

**Justification** : la colonne comportait 9 variantes du même contenu (Pro/pro/PRO, Essentiel/essentiel/ESSENTIEL, Premium/premium/PREMIUM), un problème de casse pur. Sans correction, le modèle aurait traité ces variantes comme des catégories distinctes, diluant artificiellement le signal de chaque offre réelle.

**Résultat** : 9 catégories fusionnées en 3 (pro : 2546, essentiel : 2321, premium : 1133).

## Normalisation des graphies sur `region`

**Décision** : fusion des variantes "IDF" et "Ile-de-France" (sans accent) vers la graphie de référence "Île-de-France", via `replace()`.

**Justification** : trois graphies désignaient la même région (Île-de-France : 1004, IDF : 238, Ile-de-France : 122), un problème combinant casse et abréviation, non traitable par un simple `str.lower()`.

**Résultat** : les trois variantes fusionnées en une seule catégorie "Île-de-France" (1004 + 238 + 122 = 1364 lignes). Les valeurs manquantes (473, soit 7,9 %) ne sont pas concernées par cette étape, elles seront traitées à l'imputation.

## Exclusion des variables hors périmètre

**Décision** : suppression de `score_sante_compte` et `geste_commercial_eur` du DataFrame.

**Justification** : actée dès le cadrage (data-card.md), ces deux variables sont inutilisables au moment de la décision (voir Data Card, section Production).

**Résultat** : 22 colonnes → 20 colonnes.

## Séparation de `client_id`

**Décision** : `client_id` retiré des features d'entraînement mais conservé à part (variable `identifiants`), pour pouvoir recoller les prédictions finales aux bons clients dans `predictions.csv`.

**Justification** : un identifiant technique n'a aucune valeur prédictive et ne doit jamais servir de feature au modèle, mais il reste nécessaire pour la restitution finale.

**Résultat** : 20 colonnes → 19 colonnes dans le jeu de features.

## Split train / validation / test

**Décision** : split aléatoire stratifié (et non chronologique) en 70 % train / 15 % validation / 15 % test, `random_state=42`, réalisé en deux appels de `train_test_split` (train vs reste, puis validation vs test).

**Justification du choix aléatoire plutôt que chronologique** : la colonne `date_observation` contient une seule et unique date (30/06/2026) pour les 6000 lignes. Un split chronologique n'a pas de sens en l'absence de variation temporelle réelle dans les données.

**Justification de la stratification** : la cible est déséquilibrée (14,1 % d'incidents). Sans `stratify=y`, le tirage aléatoire aurait pu produire des proportions très différentes d'un split à l'autre, rendant la comparaison train/validation/test peu fiable.

**Résultat** :

| Split | Lignes | Taux d'incidents |
| --- | --- | --- |
| Train | 4200 (70 %) | 14,1 % |
| Validation | 900 (15 %) | 14,0 % |
| Test | 900 (15 %) | 14,1 % |

Écart maximal entre splits : 0,1 point de pourcentage, largement sous le seuil de vigilance de 2 points mentionné dans les cours. Split jugé propre et représentatif.

**Règle à respecter pour la suite** : ce split est figé à partir de maintenant. L'imputation des valeurs manquantes et tout futur feature engineering devront être calculés sur `X_train` uniquement, puis appliqués tels quels à `X_val` et `X_test`, jamais recalculés dessus.