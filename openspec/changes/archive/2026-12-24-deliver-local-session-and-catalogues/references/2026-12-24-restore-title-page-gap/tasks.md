## Réalisation

- [x] 1. Rétablir l'application et l'interpolation de `titles.page_gap` en préservant les compteurs de pagination.
- [x] 2. Vérifier les titres Projet et Agents ainsi que les catalogues en atelier isolé.

## Vérifications d’atelier

- Le build parent échoue sur Projet à 390 px avec un réglage à zéro.
- Le build corrigé applique 0, 12 et 24 px à 390, 579 et 768 px sur
  Projet et Agents dans Chromium et Firefox. À 1 366 px, il rétablit
  la marge héritée en l’absence de personnalisation.
- La pagination conserve sa sélection par profil. TypeScript, Vite et
  la recette des trois catalogues avec comparaison au parent réussissent.
