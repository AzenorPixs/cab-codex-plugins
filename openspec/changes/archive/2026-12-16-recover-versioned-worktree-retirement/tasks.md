# Tâches

- [x] 1. Reconnaître la préimage importée sur preuves et conserver les modifications locales.
- [x] 2. Admettre le reçu versionné sans rejouer le commit, le tag ni l’alignement de version.
- [x] 3. Qualifier les cas valides et les divergences, puis vérifier le delta OpenSpec.

## Preuves

Les reçus `STAGE-1191-14-reprise-versionnee` et `STAGE-1191-14-openspec` attestent douze tests Git/PostgreSQL et la validation stricte du change. La recette vérifie la préimage importée, le refus d’une édition locale et la préservation des effets acquis.
