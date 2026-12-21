# Tâches

## wrap-interface-tabs — code non attribué

- [x] 1. Activer le retour à la ligne des barres concernées avec les styles partagés.
- [x] 2. Vérifier la fiche `.gitignore` sur le portail actif, puis les autres barres aux largeurs suffisantes et contraintes.
- [x] 3. Valider strictement le change OpenSpec et vérifier la cohérence des exigences.

La fiche `.gitignore` a été validée par le développeur sur le portail actif CAB 4.27.11. Chromium a utilisé la feuille CSS servie par le portail pour mesurer quatre familles de barres, à 180, 390, 900 et 1600 px. Les 16 cas n’ont montré ni défilement horizontal de la barre ni rognage du dernier onglet, qui pouvait recevoir le focus. OpenSpec strict est passé dans le worktree (reçu CAB 3207).
