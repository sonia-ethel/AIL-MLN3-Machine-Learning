# AIL-MLN3 — Auto-évaluation

Cette fiche n'est pas notée. Elle sert à **vous situer avant de vous engager dans ModelLab**, puis à vérifier que vous êtes prêt avant le rendu final.

## Comment l'utiliser

Les contenus de cours et votre propre veille sont là pour vous rendre à l'aise avec les notions ci-dessous. Passez cette fiche **deux fois** :

1. **Avant de commencer le projet** — pour repérer ce que vous devez aller consolider dans les supports du module.
2. **Avant le rendu final** — vous devez alors pouvoir répondre « oui » à l'ensemble, sans hésiter.

Si une réponse est « non » ou « pas sûr », c'est un signal : reprenez le deck correspondant, cherchez par vous-même, testez sur votre propre dataset. Personne ne viendra vérifier cette fiche — c'est votre rendu qui parlera.

## Cadrage du problème

- [x] Je sais traduire une question métier en tâche de machine learning (classification, régression, autre).
- [x] Je sais choisir une cible et une métrique alignées avec l'enjeu métier, et pas seulement avec ce qui est facile à calculer.
- [x] Je sais expliquer ce qu'est une fuite de données et repérer les situations qui y mènent.
- [x] Je sais dire, avant de commencer, ce qui rendrait mon expérimentation invalide.

## Données et features

- [x] Je sais justifier mes choix de traitement des valeurs manquantes plutôt que les appliquer par réflexe.
- [ ] Je sais construire une feature et expliquer ce qu'elle est censée capturer.
- [ ] Je sais poser des splits train/validation/test **avant** de commencer à expérimenter, pas après.
- [x] Je sais reconnaître une feature qui « triche » parce qu'elle encode indirectement la cible.

## Modélisation et comparaison

- [ ] Je sais pourquoi une baseline simple doit précéder tout modèle plus complexe.
- [x] Je sais comparer plusieurs modèles avec un protocole stable (mêmes seeds, même configuration).
- [ ] Je sais ce qu'apporte la validation croisée par rapport à un simple split unique.
- [ ] Je sais expliquer pourquoi un modèle plus complexe n'est pas automatiquement meilleur.

## Évaluation et analyse d'erreurs

- [ ] Je sais choisir une métrique adaptée à mon problème et justifier ce choix.
- [ ] Je sais qu'un score global peut cacher des faiblesses sur certains segments.
- [ ] Je sais analyser des faux positifs et des faux négatifs et en tirer une lecture utile.
- [ ] Je sais interpréter mes résultats plutôt que me contenter de les afficher.

## Limites, biais et transparence

- [ ] Je sais nommer au moins un biais simple qui pourrait affecter mon modèle.
- [ ] Je sais formuler les limites d'usage de mon modèle sans attendre qu'on me les demande.
- [ ] Je sais documenter de façon transparente les outils et l'assistance IA utilisés dans mon travail.

## Reproductibilité et restitution

- [ ] Quelqu'un d'autre pourrait rejouer mon expérimentation à partir de mon code et de mes commandes.
- [ ] Je sais expliquer pourquoi j'ai écarté certaines pistes, pas seulement celle que j'ai gardée.
- [ ] Je sais défendre mes résultats devant quelqu'un qui les questionne, y compris sur ce qu'ils ne prouvent pas.