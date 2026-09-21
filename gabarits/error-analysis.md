# Analyse d'erreurs : ModelLab

Un score global dit si le modèle marche en moyenne. Cette analyse dit **où il ne marche pas**, et c'est elle qui décide si on peut le mettre entre les mains d'une équipe support.

Modèle évalué : régression logistique `class_weight="balanced"`, seuil de décision 0,5, entraînée sur le train uniquement. Jeu utilisé : **test** (900 clients, 127 incidents), regardé une seule fois. Scripts : `evaluation.py` et `analyse_erreurs.py` (sortie complète dans `outputs/analyse_erreurs.txt`).

## Matrice de confusion

| | Prédit négatif | Prédit positif |
| --- | --- | --- |
| **Réel négatif** | 557 | 216 |
| **Réel positif** | 43 | 84 |

Lecture : le modèle détecte 84 incidents sur 127 (rappel 66,1 %), mais sur les 300 clients qu'il signale, seuls 84 ont réellement un incident (précision 28,0 %). Pour un incident détecté, il y a environ 2,6 fausses alertes.

## Coût des deux erreurs

| | Ce que ça produit concrètement | Coût pour l'entreprise |
| --- | --- | --- |
| Faux positif | Le support contacte un client qui n'aurait pas ouvert d'incident critique (216 cas sur 300 alertes). | Temps de l'équipe support et sollicitation inutile du client. Coût modéré, mais il grandit si le volume d'alertes devient ingérable. |
| Faux négatif | Un incident critique n'est pas anticipé : le client n'est pas contacté avant (43 cas sur 127 incidents). | Incident subi par le client, relation dégradée, risque de perte du client. Coût jugé plus élevé (arbitrage posé dans `data-card.md`, à confirmer avec le métier). |

**Le seuil reflète-t-il cet arbitrage ?** En partie. Le seuil est resté à 0,5, mais `class_weight="balanced"` pousse le modèle à signaler davantage : le rappel passe de 6 % (sans équilibrage) à 66 %. On accepte donc volontairement beaucoup de fausses alertes pour rater moins d'incidents, ce qui va dans le sens de la priorité au rappel. Le seuil n'a pas été optimisé séparément : c'est une piste non explorée (voir plus bas).

## Performance par segment

Score principal par segment : le **rappel** (part des vrais incidents détectés), car c'est la priorité métier. Effectif = nombre de clients, avec entre parenthèses le nombre d'incidents. Écart = rappel du segment moins rappel global (0,661).

| Segment | Effectif (dont incidents) | Rappel | Écart au score global |
| --- | --- | --- | --- |
| Global | 900 (127) | 0,661 | 0 |
| Version logicielle 4.0 | 382 (30) | 0,267 | -0,394 |
| Version logicielle 4.1 | 206 (18) | 0,500 | -0,161 |
| Version logicielle 3.2 | 93 (23) | 0,739 | +0,078 |
| Version logicielle 3.4 | 219 (56) | 0,893 | +0,232 |
| Segment Particulier | 317 (23) | 0,391 | -0,270 |
| Segment TPE | 231 (29) | 0,517 | -0,144 |
| Segment PME | 215 (36) | 0,694 | +0,033 |
| Segment ETI | 91 (21) | 0,905 | +0,244 |
| Segment Grand compte | 46 (18) | 0,889 | +0,228 |
| Offre essentiel | 362 (32) | 0,594 | -0,067 |
| Offre pro | 360 (64) | 0,609 | -0,052 |
| Offre premium | 178 (31) | 0,839 | +0,178 |
| Ancienneté 1 à 23 mois | 316 (59) | 0,763 | +0,102 |
| Ancienneté 24 à 44 mois | 289 (37) | 0,622 | -0,039 |
| Ancienneté plus de 44 mois | 295 (31) | 0,516 | -0,145 |
| 0 à 1 ticket sur 90 jours | 381 (38) | 0,342 | -0,319 |
| Plus de 2 tickets sur 90 jours | 298 (68) | 0,824 | +0,163 |
| Région Île-de-France | 277 (47) | 0,702 | +0,041 |
| Région Grand Est | 67 (11) | 0,455 | -0,206 (peu fiable) |

**Comment lire ce tableau.** Avec seulement 127 incidents au total, le rappel d'un segment de 30 incidents est incertain d'environ 15 points. Seuls les gros écarts sont retenus comme signal : la version 4.0 (-0,39), les clients qui ouvrent peu de tickets (-0,32) et les Particuliers (-0,27). La région Grand Est (11 incidents) est du bruit et n'est pas interprétée. Ces segments se recouvrent probablement (clients récents, peu actifs, sur la dernière version) : il s'agit sans doute d'**un seul phénomène** et non de trois faiblesses indépendantes, mais c'est une hypothèse qui n'a pas été vérifiée.

Un modèle correct en moyenne mais mauvais sur un segment entier est un modèle dangereux : il se trompera toujours sur les mêmes clients. La version 4.0 concentre à elle seule 22 des 43 faux négatifs.

## Exemples commentés

Ces trois cas sont des faux négatifs parmi ceux que le modèle jugeait les plus "sûrs" (probabilité d'incident entre 0,17 et 0,23, bien sous le seuil de 0,5). Les hypothèses ci-dessous sont des interprétations, pas des preuves.

### Cas 1

| | |
| --- | --- |
| Identifiant | Ligne 425 du jeu de test |
| Prédiction / réalité | Prédit : pas d'incident (probabilité 0,17). Réel : incident. |
| Variables notables | Ancienneté 102 mois, 1 utilisateur, 19,83 € par mois, 0 ticket, 0 ticket critique |
| Hypothèse d'explication | Petit compte ancien et silencieux, sans aucun signal d'alerte. Le modèle associe le risque à l'activité (tickets, utilisateurs) et n'a rien à quoi se raccrocher. |

### Cas 2

| | |
| --- | --- |
| Identifiant | Ligne 262 du jeu de test |
| Prédiction / réalité | Prédit : pas d'incident (probabilité 0,21). Réel : incident. |
| Variables notables | Ancienneté 81 mois, 15 utilisateurs, 220,75 € par mois, 4 tickets sur 90 jours, 0 ticket critique |
| Hypothèse d'explication | Ce client ouvre des tickets, mais aucun n'est critique. Les incidents détectés ont en moyenne 0,89 ticket critique contre 0,14 pour les incidents ratés : l'absence de ticket critique semble peser lourd dans la décision du modèle. |

### Cas 3

| | |
| --- | --- |
| Identifiant | Ligne 124 du jeu de test |
| Prédiction / réalité | Prédit : pas d'incident (probabilité 0,22). Réel : incident. |
| Variables notables | Ancienneté 37 mois, 1 utilisateur, 21,09 € par mois, 2 tickets sur 90 jours, 0 ticket critique |
| Hypothèse d'explication | Très petit compte avec peu d'activité. Même profil que le cas 1 : le modèle a appris que les incidents touchent surtout les gros comptes actifs. |

## Ce que l'analyse a changé

Rien n'a été modifié dans le modèle, volontairement. Le jeu de test a déjà été regardé pour l'évaluation finale : si on ajustait le modèle après cette analyse, on l'améliorerait pour ce test précis et le score ne serait plus une mesure honnête.

Les pistes identifiées sont notées comme **non explorées** : ajuster le seuil de décision, essayer un modèle capable de capter des interactions (par exemple version logicielle et activité), ou traiter la version 4.0 à part. Toute exploration future devrait se faire sur le jeu de validation, jamais sur le test.

## Biais identifiés

Le modèle détecte beaucoup mieux les incidents des gros clients actifs que ceux des petits clients discrets.

- **Par type de client** : rappel de 0,91 pour les ETI et 0,89 pour les Grands comptes, contre 0,39 pour les Particuliers et 0,52 pour les TPE.
- **Par version logicielle** : rappel de 0,89 sur la version 3.4, contre 0,27 sur la 4.0.
- **Par niveau d'activité** : rappel de 0,82 au-delà de 2 tickets sur 90 jours, contre 0,34 avec 0 ou 1 ticket.

**Ce que la donnée explique** : les incidents sont bien plus fréquents chez les gros comptes (39 % pour les Grands comptes contre 7 % pour les Particuliers) et sur les anciennes versions (25 % sur la 3.4 contre 8 % sur la 4.0). Le modèle apprend le profil dominant des incidents et passe à côté de ceux qui n'y ressemblent pas.

**Recommandation** : ne pas utiliser ce modèle seul pour les Particuliers, les TPE et la version 4.0, et le compléter par une autre surveillance pour ces clients. Suivre le rappel par segment si le modèle est déployé. Enfin, les probabilités produites avec `class_weight="balanced"` sont gonflées par rapport au vrai taux d'incident (14 %) : elles servent à **classer** les clients du plus au moins à risque, pas à lire un pourcentage réel.