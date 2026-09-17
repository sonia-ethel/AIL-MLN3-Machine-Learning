# Data Card

## Objectif

Prédire si un compte client de Véloce Services va ouvrir un incident critique dans les 30 jours suivant la date d'observation (30/06/2026), afin de permettre à l'équipe support de contacter proactivement les comptes à risque.

- **Variable cible** : `incident_30j` (binaire : 0 = pas d'incident, 1 = incident critique dans les 30 jours)
- **Type de tâche** : Classification binaire supervisée
- **Population couverte** : Ensemble des comptes clients actifs de Véloce Services, tous segments confondus (Particulier, TPE, PME, ETI, Grand compte), observés au 30/06/2026
- **Horizon temporel** : Prédiction à J0 (date d'observation) pour un événement mesuré sur les 30 jours suivants

## Données d'entrée

Deux fichiers fournis par l'équipe Véloce Services :

| Fichier | Lignes | Colonnes | Cible présente |
| --- | --- | --- | --- |
| `incidents_clients.csv` | 6 060 | 22 | Oui (`incident_30j`) |
| `clients_a_scorer.csv` | 1 500 | 21 | Non |

Distribution de la cible sur le jeu d'entraînement : **14,1 % d'incidents (classe 1), 85,9 % sans incident (classe 0)**. Déséquilibre modéré à prendre en compte dans le choix de la métrique et du protocole d'entraînement.

## Production

**Variables exclues du modèle (hors périmètre)**, avec justification chiffrée :

| Variable | Raison de l'exclusion |
| --- | --- |
| `score_sante_compte` | Absente à 100 % dans `clients_a_scorer.csv` (0 valeur distincte) : inutilisable au moment de la décision, malgré sa présence dans le dictionnaire |
| `geste_commercial_eur` | Présente à 100 % dans `clients_a_scorer.csv` mais figée à une seule valeur distincte : non-informative au moment de la décision |
| `client_id` | Identifiant technique, aucune valeur prédictive |

**Métrique principale retenue** : F1-score, avec priorité donnée au rappel plutôt qu'à la précision.

**Justification métier** : un faux négatif (incident réel non détecté) laisse un client en danger sans accompagnement, un coût jugé plus élevé qu'un faux positif (contact inutile de l'équipe support). L'accuracy est écartée car trompeuse sur un dataset déséquilibré (un modèle prédisant toujours "pas d'incident" atteindrait déjà 85,9 % d'accuracy sans avoir rien appris).


**Métrique secondaire** : AUC-PR (precision-recall), préférée à l'AUC-ROC compte tenu du déséquilibre de classes (14,1% d'incidents). L'AUC-ROC se base sur le taux de faux positifs, calculé sur l'ensemble de la classe majoritaire (85,9% sans incident) : un modèle peut obtenir un score AUC-ROC élevé tout en détectant mal les incidents, car ses erreurs sur la petite classe positive pèsent peu dans le calcul global. L'AUC-PR, en se concentrant sur la précision et le rappel de la classe positive, ne se dilue pas dans la classe majoritaire et reflète mieux la capacité du modèle à détecter les incidents, ce qui est directement aligné avec l'objectif métier.

**Métrique indicative** : AUC-ROC, conservée à titre de référence mais à interpréter avec prudence vu le déséquilibre de classes.

## Preuves

Constats issus de l'exécution de `prise_en_main.py` sur `incidents_clients.csv` (6 060 lignes) :

- **Valeurs manquantes** : `region` (7,9 %), `version_logicielle` (5,0 %), `delai_reponse_moyen_h` (17,9 %), `satisfaction_derniere_enquete` (20,9 %)
- **Codes de remplissage suspectés** (à traiter comme manquants déguisés) : `nb_utilisateurs` (maximum à 99 999, très éloigné du 75e percentile à 44) ; `delai_reponse_moyen_h` (minimum à -1,00, valeur impossible pour un délai)
- **Incohérences de graphie à normaliser** : `region` ("Île-de-France" / "IDF" / "Ile-de-France" désignent la même région) ; `offre` (variantes de casse : "Pro"/"pro"/"PRO", etc.)
- **60 lignes strictement dupliquées** à supprimer
- **Taux d'incident très variable selon le segment** : Particulier 9,3 %, TPE 12,4 %, PME 17,0 %, ETI 21,6 %, Grand compte 28,4 %
- **Erreur de typage détectée** : `version_logicielle` lue comme `float64` alors qu'il s'agit d'une catégorie ("3.2", "3.4", "4.0", "4.1")

## Limites

1. Le taux d'incident varie fortement selon le segment client (9,3 % chez les Particuliers contre 28,4 % chez les Grands comptes) : la fiabilité du modèle devra être vérifiée séparément par segment lors de l'analyse d'erreurs, une performance globale correcte pouvant masquer une sous-performance sur certains segments.
2. Les données ne couvrent qu'une seule date d'observation (30/06/2026) : rien ne garantit que le modèle généralise à d'autres périodes de l'année, notamment en cas de variation saisonnière du taux d'incident.

## Reprise dans le dossier final

Ce cadrage sert de référence pour :
- Le choix de la métrique en phase de baseline et de comparaison de modèles
- La justification des exclusions de variables (anti-leakage)
- La section "Limites" du dossier de preuves final (S04.001)
- L'analyse par segment prévue en S03.002 (analyse d'erreurs)