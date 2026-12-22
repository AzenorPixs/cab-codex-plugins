## Why

L’accueil Paquets doit regrouper les synthèses des trois sources et leurs accès aux inventaires. La page Système présente l’identité de l’hôte CAB.

## What Changes

- Déplacer les blocs APT, GitHub et Flatpak vers l’accueil Paquets, dans le même ordre.
- Conserver le bloc de l’hôte sur Système et les liens historiques vers les inventaires.
- Réutiliser la grille, les données et les états de consultation existants.

## Impact

Les deux vues React et le routage de l’index Paquets sont concernés. Les collecteurs, les API et la base de données gardent leurs contrats.

La source est l’archive `2026-12-22-add-devops-system-overview`, scénario « Consulter les moteurs de paquets » et partie responsive de « Afficher les données manquantes ». Les attestations sur l’hôte, les données et la mise en forme sont conservées dans l’archive. La répartition et le rendu des deux pages sont requalifiés dans ce change. Les archives de navigation, d’inventaire et de gestion GitHub restent les références de leurs parcours.
