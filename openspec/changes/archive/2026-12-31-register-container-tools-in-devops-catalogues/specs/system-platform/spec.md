## ADDED Requirements

### Requirement: Inventaire initial des outils de conteneurs dans DevOps

CAB MUST inscrire `containerd.io`, `docker-ce`, `docker-ce-cli`, `docker-buildx-plugin`, `docker-compose-plugin` et `docker-ce-rootless-extras` avec l’identité du dépôt Docker. CAB MUST inscrire `nvidia-container-toolkit` avec l’identité du dépôt NVIDIA Container Toolkit. CAB MUST associer `uidmap` à `docker-ce` du dépôt Docker avec une origine Debian propre au lien.

#### Scenario: Initialiser le catalogue APT

- **WHEN** CAB relève le catalogue APT d’une installation neuve ou existante
- **THEN** CAB MUST compléter les entrées absentes et le lien manquant de la fiche Docker CE du dépôt Docker
- **AND** CAB MUST préserver les métadonnées configurées et les reçus existants
- **AND** CAB MUST conserver la confirmation explicite pour toute opération système.

#### Scenario: Initialiser le catalogue GitHub

- **WHEN** CAB initialise le catalogue GitHub d’une installation neuve ou existante
- **THEN** CAB MUST inclure Dive depuis `wagoodman/dive` et Docker Compose depuis `docker/compose`
- **AND** CAB MUST préserver les fiches déjà configurées
- **AND** CAB MUST vérifier l’empreinte des artefacts Linux avant toute installation confirmée.

#### Scenario: Vérifier une archive de Dive dont le digest est absent de l’API GitHub

- **WHEN** la release `v0.13.1` de `wagoodman/dive` propose une archive Linux amd64 ou arm64 dont GitHub omet le digest
- **THEN** CAB MUST utiliser la somme SHA-256 du manifeste officiel correspondant à cette release et à cette archive
- **AND** cette règle MUST être limitée à ces artefacts.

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
