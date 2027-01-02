## MODIFIED Requirements

### Requirement: Commande système de Docker Compose installé via GitHub

CAB MUST publier la commande système de Docker Compose et vérifier sa version après chaque installation ou mise à jour confirmée du paquet GitHub.

#### Scenario: Installer ou mettre à jour Docker Compose

- **WHEN** un administrateur confirme l’installation ou la mise à jour de `docker/compose`
- **THEN** CAB MUST exposer l’exécutable géré via `/usr/local/bin/docker-compose` et créer `/usr/bin/docker-compose` comme lien vers ce chemin
- **AND** CAB MUST vérifier via ce lien que `docker-compose --version` correspond à la release confirmée avant de déclarer l’opération réussie.

#### Scenario: Chemin occupé ou vérification en échec

- **WHEN** un chemin est occupé par un fichier ou lien tiers, ou le contrôle de version échoue
- **THEN** CAB MUST signaler l’échec, préserver les fichiers tiers et conserver l’activation précédente.

#### Scenario: Désinstaller Docker Compose

- **WHEN** un administrateur confirme la désinstallation de Docker Compose
- **THEN** CAB MUST retirer uniquement les liens qui désignent la copie gérée par CAB.

#### Scenario: Reprise confirmée de Compose détecté

- **WHEN** la copie autonome détectée et ses liens correspondent aux chemins standard et à l’état confirmé
- **THEN** CAB MUST proposer sa mise à jour et sa désinstallation dans le catalogue et dans Éditer Docker
- **AND** CAB MUST remplacer ou retirer seulement les chemins contrôlés, vérifier le résultat et restaurer la préimage si la mise à jour échoue.

### Requirement: Observation du moteur Docker sur l’hôte CAB

CAB MUST présenter sur la page DevOps Docker un titre aligné sur DevOps Base de données et un bloc de style Projet, avec Éditer suivi de l’interrupteur 0/1. Le bloc MUST afficher le logo Docker avant son titre et utiliser les libellés et valeurs des blocs Projet pour les versions.

#### Scenario: Inventaire complet ou partiel

- **WHEN** CAB observe les paquets installés et configurés sur l’hôte
- **THEN** CAB MUST afficher leurs versions et positionner l’interrupteur à 1 exactement lorsque containerd.io, docker-ce, docker-ce-cli, docker-buildx-plugin et docker-compose-plugin sont tous installés
- **AND** CAB MUST distinguer la version de Compose autonome et l’état du service Docker de la présence des paquets obligatoires.

#### Scenario: Inventaire indisponible

- **WHEN** CAB ne peut pas déterminer les paquets installés
- **THEN** CAB MUST afficher l’indisponibilité et suspendre les actions dépendant de cet état.

#### Scenario: Suivi d’une opération Docker

- **WHEN** la dernière opération du moteur se termine avec succès
- **THEN** la carte Docker MUST masquer ce reçu et son identifiant
- **AND** CAB MUST continuer à afficher les opérations en cours et les échecs, et conserver les reçus dans son registre.

#### Scenario: Largeur du bloc à taille de fenêtre égale

- **WHEN** la fenêtre et les préférences de présentation sont identiques pour les pages Docker et Projet
- **THEN** la boîte extérieure du bloc Docker MUST avoir exactement la largeur du bloc Configuration de Projet en utilisant la même grille responsive
- **AND** CAB MUST réserver la même gouttière verticale dans les deux dispositions pour que la présence de la barre de défilement ne change pas cette égalité.

#### Scenario: Ordre de l’inventaire Docker

- **WHEN** la carte Docker affiche les informations de l’hôte
- **THEN** ses deux dernières lignes d’inventaire MUST être Docker Compose puis Drivers Nvidia.


## ADDED Requirements

### Requirement: Reprise de Dive détecté localement

CAB MUST proposer dans le catalogue GitHub de mettre à jour et désinstaller Dive détecté, par confirmation de sa provenance et de sa préimage.

#### Scenario: Dive détenu par Debian

- **WHEN** dpkg atteste la propriété du paquet dive sur l’exécutable
- **THEN** CAB MUST retirer via APT ou installer via APT le .deb de la release GitHub confirmée et vérifiée
- **AND** CAB MUST refuser toute mutation de paquets hors du plan Dive.

#### Scenario: Binaire Dive autonome

- **WHEN** CAB reconnaît un binaire Dive autonome fiable au chemin prévu
- **THEN** CAB MUST permettre la mise à jour et le retrait sur le fichier confirmé
- **AND** CAB MUST refuser une préimage devenue différente et vérifier le résultat.
