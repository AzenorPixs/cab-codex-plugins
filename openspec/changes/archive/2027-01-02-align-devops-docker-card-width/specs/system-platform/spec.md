## MODIFIED Requirements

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
