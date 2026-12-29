## Motivation

Sur CAB 4.31.0, le prévol concurrent et la construction du candidat privé réussissent. L’admission du test exige encore une réservation du portail actif (`stage-reservation-required`). La recette `QA-TED-CONCURRENT-LIVE-4310` a constaté le refus avant toute exécution.

## Périmètre

- Identifier côté serveur les tests liés à un candidat privé et conserver cette cible jusqu’au reçu.
- Réserver le déploiement pour les opérations sur le service actif. Vérifier la révision du candidat avant et après le test privé.
- Compléter l’exigence existante de `coding-session-autonomy` et conserver l’archive `enable-concurrent-ted-candidates`.

Le correctif ne requiert aucune migration.
