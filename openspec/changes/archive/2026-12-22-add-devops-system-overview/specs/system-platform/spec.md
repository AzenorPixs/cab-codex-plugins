## MODIFIED Requirements

### Requirement: Espace DevOps
L’espace DevOps MUST reprendre la disposition de Projets, avec une colonne gauche sans bouton d’ajout et un menu horizontal. Sa colonne gauche MUST proposer Base de Données, Docker, Frameworks, Langages, Système et Tests, dans cet ordre et avec un lien par rubrique. Le menu horizontal MUST commencer par une icône Maison accessible qui ouvre /devops. Sur /devops, la Maison MUST être l’unique entrée horizontale.

#### Scenario: Accueil DevOps
- **WHEN** l’utilisateur ouvre /devops
- **THEN** la colonne affiche les six rubriques sans bouton d’ajout et le menu horizontal affiche uniquement la Maison

#### Scenario: Langages et retour
- **WHEN** l’utilisateur active Langages ou ouvre directement /devops/languages
- **THEN** la colonne conserve les mêmes entrées et le menu horizontal affiche Maison, Go, Java, Node, Python, Rust dans cet ordre
- **AND** chaque langage ouvre sa sous-page avec le même menu horizontal et la même colonne
- **AND** la Maison ramène à /devops

#### Scenario: Navigation par rubrique
- **WHEN** l’utilisateur active Base de Données, Docker, Frameworks ou Tests
- **THEN** la rubrique correspondante s’ouvre et conserve la même colonne et le lien Maison

#### Scenario: Ouvrir les paquets système
- **WHEN** l’utilisateur active Système ou ouvre directement `/devops/system`
- **THEN** le menu horizontal propose Maison puis Paquets, qui ouvre `/devops/system/packages`

#### Scenario: Naviguer dans les paquets
- **WHEN** l’utilisateur ouvre Paquets ou accède directement à un inventaire de paquets
- **THEN** les liens APT, Github et Flatpak s’affichent dans cet ordre et pointent vers `/devops/system/packages/apt`, `/devops/system/packages/github` et `/devops/flatpak/packages/flatpak`
- **AND** la rubrique Système et le lien de la source courante indiquent la sélection

#### Scenario: Accéder directement à Flatpak
- **WHEN** l’utilisateur ouvre `/devops/flatpak`
- **THEN** le portail ouvre `/devops/flatpak/packages/flatpak` avec la même navigation que dans Paquets

## ADDED Requirements

### Requirement: Vue d’ensemble du système DevOps
La page Système MUST présenter l’hôte CAB et les moteurs APT, GitHub et Flatpak dans quatre blocs illustrés de même hauteur. Les informations MUST être exposées en lecture seule aux utilisateurs authentifiés. Les blocs MUST suivre la grille, la largeur et la typographie des blocs de la fiche Projet.

#### Scenario: Consulter les caractéristiques de l’hôte
- **WHEN** l’utilisateur ouvre `/devops/system`
- **THEN** le premier bloc affiche le logo et le nom du système, puis la distribution, la version, le nom de code, le noyau et l’architecture sur deux colonnes libellé et valeur, avec les mêmes règles typographiques que la fiche Projet

#### Scenario: Consulter les moteurs de paquets
- **WHEN** les relevés des moteurs sont disponibles
- **THEN** la page affiche les blocs APT avec le logo Debian, GitHub avec son logo et Flatpak avec son logo, dans cet ordre
- **AND** chaque bloc indique ses caractéristiques, le nombre de logiciels installés et la date du relevé existant, avec un accès à son inventaire

#### Scenario: Afficher les données manquantes
- **WHEN** une information manque ou son relevé est indisponible
- **THEN** la page affiche un état explicite et conserve le dernier relevé disponible
- **AND** les autres blocs restent consultables et les blocs s’empilent à faible largeur
