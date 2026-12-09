## Pourquoi

La page Forges masque les forges dont les variables sont absentes de `project.env`.
Leur carte doit être visible pour que l’administrateur puisse ouvrir leur configuration.

## Changements

- Présenter Git local, Forgejo, GitHub et GitLab dans cet ordre sur la page Forges d’un projet prêt.
- Garder visibles et éditables les cartes sans cible de dépôt et y afficher « Non configurée ».
- Réserver les actions et les données distantes aux cibles configurées, avec les contrôles d’accès et les diagnostics existants.

## Périmètre

Frontend, contrat OpenSpec, documentation et recette navigateur. Pas de migration.
