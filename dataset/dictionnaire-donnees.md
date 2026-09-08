# ModelLab — dictionnaire de données

## Le cas

Véloce Services est un opérateur de services numériques (fictif) qui héberge des outils métier pour des clients allant du particulier au grand compte. Son équipe support veut **anticiper les comptes qui vont ouvrir un incident critique dans les 30 jours**, pour les contacter avant que la situation ne dégénère. Vous disposez d'un extrait de sa base clients, observée le 30 juin 2026.

Deux fichiers vous sont fournis :

| Fichier | Contenu | Cible |
| --- | --- | --- |
| `incidents_clients.csv` | 6 060 comptes observés au 30/06/2026, avec ce qui s'est passé dans les 30 jours suivants. | `incident_30j` présente |
| `clients_a_scorer.csv` | 1 500 autres comptes, observés à la même date, **tels que l'équipe support les voit au moment de décider qui contacter**. | absente |

Le second fichier sert à produire des prédictions que vous joindrez à votre dossier de preuves. Les colonnes y sont celles connues à la date de scoring : ce qui n'est observé qu'après coup n'y figure pas encore.

Ces données sont synthétiques et ne décrivent aucune personne réelle. Elles n'en sont pas propres pour autant : rien dans ce fichier n'est à supposer, tout est à vérifier.

## Les variables

Une ligne = un compte client. Les montants sont en euros, les durées en heures, les compteurs sont calculés sur les 90 jours précédant la date d'observation.

| Colonne | Type | Description |
| --- | --- | --- |
| `client_id` | texte | Identifiant du compte, de la forme `CL-123456`. |
| `date_observation` | date ISO | Date à laquelle la ligne a été extraite. |
| `segment` | catégorie | Taille du client : `Particulier`, `TPE`, `PME`, `ETI`, `Grand compte`. |
| `region` | catégorie | Région administrative du siège du client. |
| `pays` | catégorie | Pays du client. |
| `canal_acquisition` | catégorie | Comment le client a été recruté : `web`, `partenaire`, `commercial`, `inconnu`. |
| `anciennete_mois` | entier | Nombre de mois depuis l'ouverture du compte. |
| `offre` | catégorie | Offre souscrite : `Essentiel`, `Pro`, `Premium`. |
| `contrat_support` | catégorie | Niveau de support contractuel : `standard`, `prioritaire`, `24-7`. |
| `nb_utilisateurs` | entier | Nombre d'utilisateurs déclarés sur le compte. |
| `montant_mensuel_eur` | décimal | Facturation mensuelle du compte. |
| `version_logicielle` | catégorie | Version de la plateforme déployée chez le client (`3.2`, `3.4`, `4.0`, `4.1`). |
| `date_derniere_maj` | date | Date de la dernière mise à jour de la plateforme chez le client. |
| `nb_tickets_90j` | entier | Tickets support ouverts par le client sur 90 jours. |
| `nb_tickets_critiques_90j` | entier | Parmi ces tickets, ceux qualifiés critiques. |
| `delai_reponse_moyen_h` | décimal | Délai moyen de première réponse du support aux tickets du client. |
| `taux_disponibilite_90j` | décimal | Disponibilité mesurée de la plateforme du client, en pourcentage. |
| `nb_incidents_reseau_90j` | entier | Incidents réseau ayant touché le client sur 90 jours. |
| `satisfaction_derniere_enquete` | entier 1-5 | Note donnée par le client à la dernière enquête de satisfaction. |
| `score_sante_compte` | entier 0-100 | Score interne de santé du compte, calculé par l'équipe Customer Success en fin de période. |
| `geste_commercial_eur` | décimal | Montant total des gestes commerciaux accordés au client sur la période. |
| `incident_30j` | 0 / 1 | **Cible.** 1 si le client a ouvert au moins un incident critique dans les 30 jours suivant la date d'observation. |

## Ce que vous devez établir vous-même

Le dictionnaire décrit ce que chaque colonne est censée contenir. Il ne dit pas si elle le contient vraiment, ni si elle a le droit de servir à prédire. Avant tout entraînement, votre carte de données doit répondre au moins à ces questions :

- Quelle est la proportion de positifs, et qu'en déduisez-vous sur la métrique à retenir ?
- Quelles colonnes ont des valeurs manquantes, et ce manque est-il informatif ?
- Quelles valeurs ne sont pas des mesures mais des codes de remplissage ?
- Quelles modalités désignent la même chose sous des graphies différentes ?
- Quelles colonnes sont connues **au moment où l'équipe support doit décider** et lesquelles ne le sont qu'après coup ? Comparez les deux fichiers : c'est la question la plus importante du module.
- Y a-t-il des lignes en double ?
- Sur quels segments le modèle sera-t-il le plus utile, et sur lesquels risque-t-il d'être le plus mauvais ?

## Format des prédictions à joindre

Un fichier `predictions.csv` avec deux colonnes : `client_id` et `proba_incident` (probabilité entre 0 et 1), une ligne par compte de `clients_a_scorer.csv`. Le seuil de décision que vous retenez, et la raison de ce choix, se défendent dans le dossier de preuves, pas dans le fichier.
