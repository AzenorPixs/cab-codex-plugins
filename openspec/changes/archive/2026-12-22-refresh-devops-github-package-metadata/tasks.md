## Réalisation

- [x] 1. Mettre en file et exécuter l’actualisation d’un seul paquet avec le collecteur existant.
- [x] 2. Afficher l’action, son état et son diagnostic, puis vérifier les deux destinations de la première colonne.
- [x] 3. Valider le delta OpenSpec, le moteur sur PostgreSQL isolé et le tableau dans Chromium et Firefox.

## Provenance

Le change `manage-github-packages-from-devops` apporte ses scénarios de consultation et d’état, ses tâches 2 et 3 et ses preuves moteur et Web. Les interactions touchées sont requalifiées dans ce change. Les reçus d’installation et de désinstallation et le registre restent documentés à la source. `add-devops-system-inventory` fournit la navigation et la conservation des relevés.

## Vérifications

OpenSpec strict : `CAB-GITHUB-PACKAGE-REFRESH-GIT-20261222-openspec`.
Moteur PostgreSQL : `STAGE-1252-11-refresh-engine` (5 tests).
TypeScript, Vite, Chromium et Firefox : `STAGE-1252-11-refresh-web`.
Les essais emploient des réponses Github contrôlées dans l’atelier.
