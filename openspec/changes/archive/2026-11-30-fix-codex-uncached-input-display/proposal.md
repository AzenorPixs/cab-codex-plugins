# Afficher l’entrée Codex hors cache dans le cycle

Code non attribué.

## Pourquoi

Le tableau du cycle affiche actuellement dans `Te` l’entrée totale de Codex,
qui comprend les lectures dans le cache déjà affichées dans `Tr`.
Ce chevauchement empêche la comparaison directe entre les deux volumes.

## Changements

- Présenter dans `Te` les tokens d’entrée non relus dans le cache, à partir des
  mesures natives déjà persistées.
- Conserver les valeurs brutes pour les preuves et les statistiques, ainsi que
  les bases tarifaires, les sorties et les compteurs de cache.
- Conserver l’entrée native d’OpenCode, déjà distincte des lectures du cache.

## Impact

Le calcul s’applique aux vues et cumuls du cycle par rôle. Les enregistrements
existants restent exploitables sans migration de données.
