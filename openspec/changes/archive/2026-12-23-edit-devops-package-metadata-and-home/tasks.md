## Réalisation

- [x] 1. Faire pointer Maison vers l’accueil Paquets sur les quatre routes.
- [x] 2. Implémenter et vérifier les écritures administrateur dans les trois catalogues.
- [x] 3. Ajouter et vérifier les fiches d’édition préremplies, l’annulation et les erreurs.
- [x] 4. Qualifier OpenSpec, les contrôles PostgreSQL et navigateur, puis le portail actif.

Sous-lot `edit-devops-package-metadata-and-home`, code non attribué.

## Provenance

- `add-devops-navigation`, `add-devops-system-inventory`, `add-devops-system-overview`, `move-devops-package-summary-to-packages` et `align-devops-package-pages-with-cab` fournissent les scénarios d’accès, de sélection et la recette des routes Web. La navigation Maison est requalifiée par la tâche 1. Les blocs de synthèse, la présentation et la collecte restent documentés à la source.
- `manage-apt-packages-and-repositories-from-devops` fournit le contrôle des index, des provenances et des paquets liés, et les preuves moteur et Web. Les tâches 2 et 3 reprennent ces critères pour l’édition. Les actions APT, la gestion des dépôts et les règles de désinstallation restent documentées à la source.
- `manage-github-packages-from-devops` et `refresh-devops-github-package-metadata` fournissent la configuration du catalogue, le choix de release et les scénarios de conservation de l’état. Leurs preuves PostgreSQL et navigateur servent de référence pour les tâches 2 à 4. Les installations, reçus et actualisations restent documentés à la source.
- `manage-flatpak-packages-from-devops` et `allow-flatpak-catalog-registration` fournissent l’identité Flathub, le formulaire administrateur et la recette du catalogue. Les tâches 2 à 4 requalifient l’édition de la ligne. Les inscriptions, l’inventaire et les opérations Flatpak restent documentés à la source.

## Qualification

Le portail actif sert la génération Paquets requalifiée sur CAB 4.28.3.
Les reçus `PKGMETA-4283-canon-validation`, `PKGMETA-4283-before-stage-web`
et `PKGMETA-4283-before-stage-catalogues` couvrent OpenSpec strict, la
compilation TypeScript/Vite et 20 contrôles PostgreSQL isolés.

Les reçus historiques `PKGMETA-browser-chromium` et
`PKGMETA-browser-firefox` couvrent le parcours des quatre liens Maison et
des trois fiches avec API de recette. Les huit sources qualifiées ont été
réintégrées sur la nouvelle base, puis le service a attesté le Web, le
runtime et le schéma. Les quatre routes du portail répondent en HTTP 200.
Le point de restauration antérieur a été vérifié après CABU et après la
nouvelle bascule.
