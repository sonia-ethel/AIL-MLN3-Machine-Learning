# Carte de modèle — ModelLab 

Fiche du modèle retenu, écrite pour quelqu'un qui devra décider s'il le met en production. Elle tient sur une page et ne suppose pas que le lecteur a lu votre code. 

## Identité 

| | | | --- | --- | | Nom du modèle | | | Algorithme | | | Version des données d'entraînement | | | Date d'entraînement | | | Auteur | | 

## Ce qu'il prédit 

En une phrase, dans le vocabulaire du métier — pas dans celui du ML. « La probabilité qu'un compte ouvre un incident critique dans les trente jours », pas « une classification binaire sur la variable cible ». 

## Entrées attendues 

| Variable | Type | Obligatoire | Comportement si absente | | --- | --- | --- | --- | | | | | | 

## Sortie 

| | | | --- | --- | | Format | | | Plage de valeurs | | | Seuil de décision retenu | | | Comment ce seuil a été choisi | | Le seuil n'est pas un détail technique : c'est lui qui décide combien de clients seront contactés pour rien, et combien seront oubliés. Dites quel arbitrage vous avez fait. 

## Performance 

| Métrique | Entraînement | Validation | Test | | --- | --- | --- | --- | | | | | | Reportez aussi la performance de la baseline sur la même ligne d'évaluation — un chiffre seul ne veut rien dire. 

## Conditions d'usage Ce pour quoi ce modèle a été construit, et ce pour quoi il ne doit pas servir. 

- **Usage prévu** : 
- **Hors périmètre** : 
- **Population sur laquelle il a été validé** : 
- **Populations où il n'a pas été validé** : 

## Limites connues 

Les segments où le modèle est faible, les hypothèses qu'il fait sur la donnée, ce qui le ferait vieillir. Un modèle entraîné sur une période donnée se dégrade quand le métier change : dites à quelle échéance vous le réévalueriez. 

## Reproduire ce modèle 

Les commandes exactes, dans l'ordre, depuis le dépôt propre. Quelqu'un doit pouvoir retrouver vos chiffres sans vous poser de question. ``` ``` 

## Usage d'outils d'IA générative 
Ce que vous avez utilisé, pour quoi, et ce que vous avez vérifié vous-même. 
Voir la [Charte IA - ETNA](https://pedagit.etna.io/meta/chartes-ia-etna).