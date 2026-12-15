# Catalogue des modèles de projet

## Objectif

Afficher sur `/templates` les huit fiches existantes dans un tableau qui donne accès au document, à sa révision, à sa version, à ses compteurs et à sa dernière modification. Donner aux administrateurs deux accès directs aux éditeurs des quatre documents disponibles.

## Périmètre

Étendre la table PostgreSQL `project_templates` et diffuser les champs affichables du catalogue par une table de projection dédiée à Electric. Conserver les routes des fiches, les documents distribués, les personnalisations, les variables de publication de CODING_RULES.md et les contrôles d’accès et de révision.

## Provenance OpenSpec

Capacité canonique `system-platform`, exigences « Espace Modèles » et « Consultation des modèles distribués ». Conserver intégralement les archives suivantes et leurs tâches et preuves historiques.

- `2026-12-03-add-template-navigation` fournit les huit routes et leur ordre. Revalider les liens du tableau et l’ouverture directe.
- `2026-12-03-distribute-project-templates` fournit les quatre contenus initiaux et leur distribution Debian. Revalider l’alimentation du catalogue.
- `2026-12-03-show-template-section-headings` couvre les titres dans les fiches. Rejouer le contrôle des fiches lors de la recette navigateur.
- `2026-12-06-edit-distributed-project-templates` couvre les droits, la persistance et les conflits. Revalider ces scénarios depuis les deux overviews.

Code non attribué.
