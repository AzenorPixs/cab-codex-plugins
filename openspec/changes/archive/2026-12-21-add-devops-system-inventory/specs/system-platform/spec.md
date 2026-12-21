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
- **THEN** le menu horizontal propose Maison puis Paquet, qui ouvre `/devops/system/packages`

#### Scenario: Naviguer dans les paquets
- **WHEN** l’utilisateur ouvre Paquet ou accède directement à un inventaire de paquets
- **THEN** les liens APT, Github et Flatpak s’affichent dans cet ordre et pointent vers `/devops/system/packages/apt`, `/devops/system/packages/github` et `/devops/flatpak/packages/flatpak`
- **AND** la rubrique Système et le lien de la source courante indiquent la sélection

#### Scenario: Accéder directement à Flatpak
- **WHEN** l’utilisateur ouvre `/devops/flatpak`
- **THEN** le portail ouvre `/devops/flatpak/packages/flatpak` avec la même navigation que dans Paquet

## ADDED Requirements

### Requirement: Inventaire des paquets système
CAB MUST collecter les paquets Debian installés, les installations système détectées pour les logiciels GitHub gérés par DIU et les applications Flatpak système. CAB MUST conserver dans la table PostgreSQL `devops` le dernier relevé réussi par source, sa provenance, sa date et le résultat de la dernière tentative. L’API d’inventaire MUST exiger une authentification et lire la table sans lancer de collecte.

#### Scenario: Relire un relevé après redémarrage
- **WHEN** une collecte réussit et que CAB redémarre
- **THEN** l’API restitue le dernier relevé conservé et sa date

#### Scenario: Source indisponible
- **WHEN** une collecte échoue
- **THEN** le portail indique l’indisponibilité de la source et conserve la dernière collecte réussie de cette catégorie
- **AND** une collecte aboutissant sans logiciel est distinguée d’une source indisponible
