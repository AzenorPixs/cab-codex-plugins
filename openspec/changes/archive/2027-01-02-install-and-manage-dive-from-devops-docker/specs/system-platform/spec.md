## MODIFIED Requirements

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

#### Scenario: Installation neuve de Dive

- **WHEN** un administrateur confirme l’installation de Dive absent depuis le bloc Docker ou le catalogue GitHub
- **THEN** CAB MUST télécharger le .deb GitHub de la version et de l’architecture confirmées, vérifier son empreinte et son identité puis l’installer via APT
- **AND** CAB MUST confirmer que le paquet possède /usr/bin/dive et que la commande retourne la version attendue.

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
- **THEN** ses trois dernières lignes d’inventaire MUST être Docker Compose, Dive puis Drivers Nvidia.

#### Scenario: Etat et opérations de Dive dans Docker

- **WHEN** CAB lit l’état local de Dive
- **THEN** CAB MUST calculer DIVE depuis l’exécutable observé et afficher sa version, son absence ou l’état indisponible
- **AND** CAB MUST proposer les opérations confirmées depuis Éditer et conserver Dive lors du retrait du moteur Docker.


## ADDED Requirements

### Requirement: Téléchargements GitHub temporaires et nettoyés

CAB MUST télécharger les fichiers d’artefacts GitHub dans un espace privé dédié sous /tmp.

#### Scenario: Succès, échec ou interruption du worker

- **WHEN** une tentative se termine ou qu’un worker reprend une tentative abandonnée
- **THEN** CAB MUST retirer ses seuls fichiers temporaires sous /tmp après avoir exclu un autre téléchargement actif
- **AND** les installations actives et les reçus MUST rester disponibles.
