## Réalisation

- [x] 1. Prendre en charge un plan mixte approuvé et une empreinte schéma stable au prévol, à la bascule et à la restauration.
- [x] 2. Vérifier le refus des plans contradictoires, l’absence d’opération de migration, les empreintes et le maintien du contrat des migrations.
- [x] 3. Valider OpenSpec strict et la cohérence de la documentation technique.

## Preuves

- `STAGE-1176-8-openspec` valide le change en mode strict.
- `STAGE-1176-8-qualification-ted-runtime` vérifie les plans approuvés,
  la bascule et la restauration sans migration, et le refus d’un schéma divergent.
- `SCM-TED-RUNTIME-20261215-7-syntax` compile les cinq fichiers Python concernés.

La recette de bascule sur le portail actif suit l’activation du paquet et
la reprise du RUN Export.
