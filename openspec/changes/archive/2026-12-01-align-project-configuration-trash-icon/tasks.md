## 1. Réalisation et qualification

- [x] 1.1 Implémenter et vérifier la prévisualisation, la purge des données CAB et les protections du dossier.
- [x] 1.2 Implémenter et vérifier le parcours de la corbeille et les deux confirmations.
- [x] 1.3 Vérifier la cohérence OpenSpec et documentaire.

## 2. Correctif visuel de Configuration

- [x] 2.1 Aligner le style et les dimensions de la corbeille sur ceux du stylo.
- [x] 2.2 Vérifier le rendu et le parcours de suppression dans Chromium et Firefox.

## Sous-lots normalisés

Repère provisoire `align-project-configuration-trash-icon`, code non attribué. Les références antérieures restent dans les [tâches historiques](historique/2026-12-01-delete-project-from-configuration/tasks.md).

- Purge et option disque, tâche 1.1. Contrôle PostgreSQL et système de fichiers sur des projets jetables. VALIDÉ le 1 décembre 2026, reçu CAB 1472 (six scénarios PostgreSQL).
- Parcours Configuration et cohérence, tâches 1.2 et 1.3. Contrôles navigateur et OpenSpec. VALIDÉ le 1 décembre 2026, reçu CAB 1473 (TypeScript, Vite, Chromium et Firefox) et validation stricte du change.

Revue du 1 décembre 2026 : PROJECT.md, TECHNICAL.md, BUILD.md, README.md, CHANGELOG.md, la cartographie et le registre ont été actualisés dans le périmètre du change. AGENTS.md et DEVOPS.md restent applicables aux mêmes règles et outils.

- Cohérence des actions de configuration, tâches 1.2, 2.1 et 2.2. Contrôles de dimensions, de bordures, d’alignement et du parcours dans Chromium et Firefox. La tâche 1.2 conserve son reçu historique 1473 et est rouverte pour la régression visuelle. VALIDÉ le 1 décembre 2026, reçu CAB 1476 (TypeScript, Vite, Chromium et Firefox).
