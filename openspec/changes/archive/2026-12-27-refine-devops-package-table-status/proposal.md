# Affiner le tableau des dépôts APT et les états des catalogues

## Pourquoi

Le nom des dépôts APT porte actuellement la suite et l’état sur une seconde ligne. Les URL longues influencent la place disponible pour les autres colonnes.

## Périmètre

- Afficher Suite et État dans des colonnes dédiées du tableau des dépôts APT.
- Tronquer visuellement les URL longues et fournir l’adresse complète.
- Réserver à Clé GPG la largeur de l’empreinte et de la date, sans ellipse.
- Harmoniser les pictogrammes Installé et Absent dans les trois catalogues de paquets.

## Sources

Le delta complète les exigences Administration des dépôts APT et Présentation cohérente des pages Paquets DevOps de system-platform. Il s’appuie sur les archives manage-apt-packages-and-repositories-from-devops, align-devops-package-pages-with-cab et fix-devops-package-update-tooltip, notamment leurs parcours de consultation et d’accès au détail par les pictogrammes.
