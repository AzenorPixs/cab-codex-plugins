## Réalisation

- [x] 1. Intégrer la recette et sa commande npm.
- [x] 2. Vérifier les deux largeurs et navigateurs en atelier, avec et sans build parent.
- [x] 3. Prouver la détection d'une augmentation de marge APT dans un build isolé.

## Vérifications d’atelier

Sur HVP1, Chromium et Firefox ont vérifié les trois profils à 390 et
1 440 px, avec le seul candidat puis avec le parent `e0b226a4`.
Les catalogues conservent 0 px sous le titre au profil par défaut et
la parité dans les profils administrateur et personnalisé. La navigation
APT Paquets → Dépôts → Paquets réussit. La marge APT forcée à 13 px
dans une copie du build produit l’échec attendu.
