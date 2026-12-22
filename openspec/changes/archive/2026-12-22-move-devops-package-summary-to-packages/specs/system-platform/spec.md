## MODIFIED Requirements

### Requirement: Vue d’ensemble du système DevOps

La page Système MUST présenter l’hôte CAB dans un bloc illustré. La page Paquets MUST présenter les moteurs APT, GitHub et Flatpak dans trois blocs illustrés de même hauteur. Les informations MUST être exposées en lecture seule aux utilisateurs authentifiés. Les blocs MUST suivre la grille, la largeur et la typographie des blocs de la fiche Projet.

#### Scenario: Consulter les caractéristiques de l’hôte

- **WHEN** l’utilisateur ouvre Système à la route `/devops/system`
- **THEN** le seul bloc affiche le logo et le nom du système, puis la distribution, la version, le nom de code, le noyau et l’architecture sur deux colonnes libellé et valeur, avec les mêmes règles typographiques que la fiche Projet
- **AND** le lien Paquets ouvre `/devops/system/packages`

#### Scenario: Consulter les moteurs de paquets

- **WHEN** l’utilisateur ouvre Paquets à la route `/devops/system/packages`
- **THEN** la page affiche les blocs APT avec le logo Debian, GitHub avec son logo et Flatpak avec son logo, dans cet ordre
- **AND** chaque bloc indique ses caractéristiques, le nombre de logiciels installés et la date du relevé existant, avec un accès à son inventaire

#### Scenario: Afficher les données manquantes

- **WHEN** une information manque ou son relevé est indisponible
- **THEN** le bloc affiche un état explicite et conserve le dernier relevé disponible
- **AND** les autres blocs restent consultables et les blocs de Paquets s’empilent à faible largeur
