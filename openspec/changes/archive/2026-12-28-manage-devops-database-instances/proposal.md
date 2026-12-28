## Motivation

Les administrateurs doivent distinguer les paquets PostgreSQL installables, les clusters de l’hôte et les bases qu’ils hébergent.

## Périmètre

- Présenter les instances dans DevOps et ouvrir une fiche par cluster existant.
- Observer et enregistrer les métadonnées des clusters, allouer les ports et encadrer les changements de configuration.
- Afficher les bases, leurs chemins, tailles et utilisateurs. Donner accès aux droits de chaque base et à l’édition des rôles.
- Reprendre les scénarios applicables des archives `manage-devops-postgresql-versions`, `restrict-devops-postgresql-catalogue` et le modèle d’en-tête du change `align-devops-package-pages-with-cab`. Conserver leurs archives et leurs preuves.

## Impact

Le delta complète `system-platform`. Une migration additive crée une table de métadonnées par cluster. Les opérations APT restent rattachées à la majeure.
