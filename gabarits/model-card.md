# Carte de modèle : ModelLab

Fiche du modèle retenu, écrite pour quelqu'un qui devra décider s'il le met en production. Elle ne suppose pas que le lecteur a lu le code.

## Identité

| | |
| --- | --- |
| Nom du modèle | ModelLab, régression logistique équilibrée (v1) |
| Algorithme | Régression logistique (scikit-learn 1.9.0), `max_iter=1000`, `class_weight="balanced"`, `random_state=42`, variables mises à l'échelle par `StandardScaler` ajusté sur le train uniquement |
| Version des données d'entraînement | `incidents_clients.csv` (6 060 lignes brutes, 60 doublons stricts retirés, soit 6 000 lignes), observation au 30/06/2026. Découpage stratifié 70/15/15 : 4 200 train, 900 validation, 900 test, 42 colonnes après encodage (`outputs/splits/`) |
| Date d'entraînement | 21/09/2026 (exécution de `evaluation.py`) |
| Auteur | Sonia-Ethel Montchon |

## Ce qu'il prédit

Un score de risque, entre 0 et 1, qu'un compte client de Véloce Services ouvre un incident critique dans les trente jours. Ce score sert à classer les clients du plus au moins à risque pour décider lesquels contacter en priorité.

## Entrées attendues

| Variable | Type | Obligatoire | Comportement si absente |
| --- | --- | --- | --- |
| `anciennete_mois`, `nb_utilisateurs`, `montant_mensuel_eur`, `nb_tickets_90j`, `nb_tickets_critiques_90j`, `delai_reponse_moyen_h`, `taux_disponibilite_90j`, `nb_incidents_reseau_90j`, `satisfaction_derniere_enquete` | Numérique | Non | Remplacée par la médiane du jeu d'entraînement |
| `jours_depuis_maj` (calculée à partir d'une date de dernière mise à jour, formats de date mixtes) | Numérique | Non | Remplacée par la médiane du jeu d'entraînement |
| `version_logicielle`, `segment`, `offre`, `region`, `canal_acquisition`, `contrat_support` | Catégorielle (encodage one-hot) | Non | Remplacée par la modalité la plus fréquente ; une modalité jamais vue à l'entraînement est ignorée (`handle_unknown="ignore"`) |
| `nb_utilisateurs = 99999` et `delai_reponse_moyen_h = -1` | Codes de remplissage | Non | Traités comme des valeurs manquantes |

Variables volontairement exclues : `score_sante_compte` (vide à 100 % dans le fichier à scorer), `geste_commercial_eur` (une seule valeur dans le fichier à scorer), `pays` et `date_observation` (une seule valeur), `client_id` (identifiant technique).

## Sortie

| | |
| --- | --- |
| Format | Une probabilité `proba_incident` par client (fichier `predictions.csv` : `client_id`, `proba_incident`), et un verdict 0 ou 1 dérivé de cette probabilité |
| Plage de valeurs | 0 à 1 |
| Seuil de décision retenu | 0,5 (seuil par défaut de scikit-learn) |
| Comment ce seuil a été choisi | Il n'a pas été optimisé séparément. C'est `class_weight="balanced"` qui déplace l'arbitrage vers le rappel : sans équilibrage le modèle détecte 6 % des incidents, avec équilibrage 65 % (validation) |

**Arbitrage assumé.** Le modèle accepte beaucoup de fausses alertes pour rater moins d'incidents : sur le test, 300 clients sont signalés dont 84 ont réellement un incident, soit environ 2,6 fausses alertes pour un incident détecté. Ce choix vient de la priorité donnée au rappel dans `data-card.md` (un incident raté coûte plus cher qu'une fausse alerte).

**Attention à la lecture des probabilités.** Avec `class_weight="balanced"`, les probabilités sont gonflées par rapport au vrai taux d'incident (environ 14 %). Elles servent à **classer** les clients, pas à lire un pourcentage réel.


Les probabilités de `predictions.csv` sont calibrées par `CalibratedClassifierCV` (méthode sigmoïde, validation croisée à 5 folds) pour refléter le vrai taux d'incident, contrairement aux probabilités brutes du modèle équilibré utilisées pour les métriques de classification. Vérification : sur les 1 500 clients à scorer, la probabilité moyenne prédite est de 0,139, à comparer au taux d'incident réel de 0,141 dans les données d'entraînement, un écart de 0,002.


## Performance

Régression logistique équilibrée, seuil 0,5. Le jeu de test a été utilisé une seule fois, pour l'évaluation finale.

| Métrique | Entraînement | Validation | Test |
| --- | --- | --- | --- |
| F1 (classe incident) | 0,373 | 0,380 | 0,393 |
| Précision | 0,264 | 0,268 | 0,280 |
| Rappel | 0,633 | 0,651 | 0,661 |
| AUC-PR (métrique secondaire de référence) | 0,331 | 0,323 | 0,362 |
| AUC-ROC (indicatif seulement) | 0,737 | 0,728 | 0,739 |

Les scores d'entraînement, de validation et de test sont très proches (F1 de 0,373, 0,380 et 0,393) : pas de surapprentissage. Le modèle est simple et modeste : il ne fait pas beaucoup mieux sur les données qu'il a vues que sur celles qu'il n'a jamais vues


**Baseline** (`DummyClassifier`, prédit toujours "pas d'incident") : F1 = 0,000 et rappel = 0,000 sur chaque jeu, par construction. Pour l'AUC-PR, le repère du hasard est le taux d'incident, environ 0,141 : le modèle fait environ 2,6 fois mieux (0,362).

**Stabilité.** Validation croisée à 5 folds sur le train : F1 moyen 0,359, écart-type 0,028. Le modèle a été préféré à la Random Forest équilibrée (validation : F1 0,256, rappel 0,20 ; validation croisée : moyenne 0,236).

## Conditions d'usage

- **Usage prévu** : aider l'équipe support à prioriser les clients à contacter avant qu'un incident critique ne survienne. Le score aide à décider, il ne décide pas seul.
- **Hors périmètre** : prédire la gravité ou la date d'un incident, tout autre horizon que trente jours, toute décision automatique sans intervention humaine, tout usage en dehors de Véloce Services.
- **Population sur laquelle il a été validé** : clients de Véloce Services en France, observés au 30/06/2026, avec un jeu de test de 900 clients (127 incidents) issu de la même extraction que le train.
- **Populations où il n'a pas été validé** : clients d'autres pays, d'autres périodes, versions logicielles ou offres absentes de l'extraction. Aucune validation dans le temps n'a été faite (le découpage est aléatoire). Il est aussi peu fiable sur certains segments (voir plus bas).

## Limites connues

- **Segments faibles** (détail dans `error-analysis.md`) : rappel de 0,27 sur la version logicielle 4.0 (contre 0,89 sur la 3.4), de 0,39 pour les clients de segment Particulier (0,91 pour les ETI), et de 0,34 pour les clients ayant 0 ou 1 ticket sur 90 jours (0,82 au-delà de 2). Le modèle rate surtout les incidents de clients petits et discrets. Ces segments se recouvrent probablement.
- **Hypothèses sur la donnée** : les variables décrivent l'état des comptes au 30/06/2026, et on suppose que les clients à scorer sont observés dans les mêmes conditions. Les valeurs manquantes sont remplacées par la médiane ou le mode, ce qui suppose qu'elles ne sont pas informatives.
- **Limites du modèle** : un modèle linéaire ne capte pas les interactions entre variables (par exemple version logicielle et activité). Les probabilités brutes du modèle équilibré ne sont pas calibrées ; celles de predictions.csv ont été recalibrées (voir « Sortie »).

- **Limites de l'évaluation** : avec 127 incidents dans le test, les écarts de rappel inférieurs à environ 15 points sur un segment sont dans le bruit. Dans la validation croisée, le scaler a été ajusté sur tout le train avant les folds, une fuite légère qui ne change pas la conclusion.
- **Ce qui le ferait vieillir** : un changement de la répartition des versions logicielles, des offres ou du taux d'incident. **Réévaluation recommandée** : tous les trimestres, en comparant le rappel par segment à celui de ce document.

## Reproduire ce modèle

Depuis un dépôt propre, avec Python 3.14 et les versions figées de `requirements.txt` (numpy 2.5.3, pandas 3.0.5, scikit-learn 1.9.0) :

```
git clone <url du dépôt>
cd AIL-MLN3
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python verif_doublon.py      # nettoyage, features, splits (outputs/splits/)
python baseline.py           # baseline et comparaison des modèles (validation)
python evaluation.py         # métriques finales, validation puis test
python analyse_erreurs.py    # analyse par segments
```

Toutes les graines sont fixées à 42. La régression logistique se reproduit exactement chez la professeure ; un écart léger a été signalé sur la Random Forest (modèle écarté), probablement lié à l'environnement, et il est documenté dans `experiment-log.md`.

## Usage d'outils d'IA générative

- **Outil utilisé** : Claude (Anthropic), assistant conversationnel, tout au long du projet.
- **Pour quoi** : comprendre les notions de machine learning (baseline, fuite de données, métriques, validation croisée) à l'aide d'analogies ; obtenir des propositions de code (nettoyage, baseline, évaluation, analyse d'erreurs) ; structurer et mettre en forme les documents à partir des gabarits ; analyser les retours de la professeure.
- **Ce que j'ai fait moi-même** : les choix de cadrage (cible, priorité au rappel), l'exécution de tous les scripts sur ma machine, la correction du bug de reproductibilité et la fixation des versions, la vérification des résultats (par exemple retrouver F1 = 0,380 sur la validation avant d'évaluer sur le test) et les décisions sur ce qui est retenu ou écarté. Tous les chiffres de ce document proviennent des sorties de mes scripts, pas d'une génération par l'IA.
- **Données** : jeu fictif fourni par l'école (Véloce Services est un opérateur fictif), sans donnée personnelle réelle.

Voir la [Charte IA - ETNA](https://pedagit.etna.io/meta/chartes-ia-etna).