## MODIFIED Requirements

### Requirement: Inventaire des paquets système
CAB MUST collecter les paquets Debian installés, les applications Flatpak système et lire les paquets Github du catalogue CAB. CAB MUST conserver dans la table PostgreSQL `devops` le dernier relevé réussi par source, sa provenance, sa date et le résultat de la dernière tentative. L’API d’inventaire MUST exiger une authentification et lire la table sans lancer de collecte.

#### Scenario: Relire un relevé après redémarrage
- **WHEN** une collecte réussit et que CAB redémarre
- **THEN** l’API restitue le dernier relevé conservé et sa date

#### Scenario: Source indisponible
- **WHEN** une collecte échoue
- **THEN** le portail indique l’indisponibilité de la source et conserve la dernière collecte réussie de cette catégorie
- **AND** une collecte aboutissant sans logiciel est distinguée d’une source indisponible

## ADDED Requirements

### Requirement: Catalogue Github administrable depuis DevOps

CAB MUST conserver les métadonnées de chaque paquet Github en PostgreSQL. Un administrateur MUST pouvoir ajouter un dépôt Github public par nom et URL, puis configurer le canal et l’artefact. CAB MUST inclure par défaut Codex CLI et OpenCode CLI stable en version majeure 2.

#### Scenario: Consulter les paquets

- **WHEN** l’utilisateur ouvre l’onglet Github
- **THEN** CAB MUST afficher Application et Paquet sur deux lignes, Version Locale, Version Github, État, Horodatage sur deux lignes et Actions
- **AND** CAB MUST appliquer la typographie Sessions, trois lignes minimum, dix paquets maximum par page, recherche et navigation

#### Scenario: Exécuter une opération

- **WHEN** l’administrateur confirme Installer, Mettre à jour ou Désinstaller dans l’overview
- **THEN** CAB MUST vérifier l’artefact, exposer les états applicables et garder un reçu
- **AND** Désinstaller MUST être visible uniquement si le paquet est installé et MUST préserver ses données et sa configuration

#### Scenario: État vérifié indépendamment

- **WHEN** une source est indisponible ou un paquet est en retard
- **THEN** CAB MUST rendre le diagnostic ou l’icône d’actualisation avec une infobulle
- **AND** CAB MUST conserver les métadonnées vérifiées et laisser les autres paquets consultables.
