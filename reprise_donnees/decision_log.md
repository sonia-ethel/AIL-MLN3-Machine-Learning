# Decision Log — Reprise de données ModelLab

Ce journal trace, dans l'ordre chronologique, chaque décision de nettoyage appliquée à `incidents_clients.csv`, avec sa justification.

## Doublons

**Décision** : suppression de 60 lignes strictement dupliquées (120 lignes concernées avant suppression, soit 60 paires).

**Vérification effectuée** : comparaison entre le nombre de lignes ayant un `client_id` dupliqué (120) et le nombre de lignes strictement identiques sur toutes les colonnes (120). Les deux chiffres correspondent exactement, confirmant qu'il s'agit d'une erreur d'extraction (doublons stricts), pas de plusieurs observations légitimes du même client à des dates différentes.

**Méthode** : `df.drop_duplicates(keep="first")`, la première occurrence de chaque paire est conservée (les deux étant strictement identiques, ce choix est arbitraire et sans impact).

**Résultat** : 6 060 lignes → 6 000 lignes.

---

## Type de `version_logicielle`

*(à compléter une fois le résultat du `value_counts()` obtenu)*

## Code de remplissage sur `nb_utilisateurs`

*(à compléter une fois l'ampleur du problème vérifiée)*

## Code de remplissage sur `delai_reponse_moyen_h`

*(à compléter une fois l'ampleur du problème vérifiée)*