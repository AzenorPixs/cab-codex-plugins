## Provenance

Ce correctif prolonge le passage explicite introduit par `2026-12-30-validate-all-session-stages-before-archival` et la clôture sur preuve de reprise de `2026-12-30-close-development-run-from-delivered-recovery`. Les archives et reçus historiques restent conservés.

## Décisions

Le statut du passage terminé est séparé du fait qu’il émet ou non un effet. La clôture et l’archivage final contrôlent les reçus d’ouverture et de validation du même passage. Une correction administrative vérifie le RUN, le reçu lié, les tentatives et les horodatages avant de corriger un état historique SKIPPED. Les passages administratifs réels appartiennent à un cycle lorsqu’ils sont effectués. L’absence de compteurs reste explicite.

## Contrôles

Vérifier la clôture refusée en cas d’étape manquante, les dispenses terminées et l’affichage de la provenance. Qualifier la correction historique et son idempotence.
