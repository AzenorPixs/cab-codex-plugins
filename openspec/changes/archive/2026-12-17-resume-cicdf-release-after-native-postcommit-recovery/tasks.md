# Tâches

- [x] T1. Corréler l’intention native et les marqueurs des étapes en attente et de la release échouée.
- [x] T2. Attester le commit courant avec l’effet Git exact de reprise et conserver les preuves antérieures.
- [x] T3. Qualifier la recette HVP1 avec les deux reprises, un second contexte, les refus, la perte de réponse, la concurrence et les interruptions.
- [x] T4. Documenter les preuves et présenter le dossier à la revue distincte.

Le 17 décembre 2026, le contrôle natif `STAGE-1205-8-reprise-postcommit-hvp1` a terminé avec un code 0 et l’empreinte `4c2d9e2be51a9c31235b24b30905f43a3fa54eb98b50d54eed07b89c1ceb85bd`. Il vérifie douze tests ciblés et les objets et reçus bruts de trois scénarios. La recette utilise le moteur Docker de HVP1, PostgreSQL isolé et les dépôts et registres de test. Les adaptateurs de test effectuent les opérations Git et OCI sur ces seules destinations, tandis que le moteur de reprise native enregistre les transitions du reçu.

Le développeur a accepté le correctif 4.22.4 sur ces preuves le 17 décembre 2026 et autorisé l’archivage, CICDF et CABU sur HVP1 dans le même RUN. La reprise du déclarant et la résolution de l’incident relèvent de leur validation propre.
