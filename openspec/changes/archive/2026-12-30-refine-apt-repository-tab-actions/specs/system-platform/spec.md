## ADDED Requirements

### Requirement: Commandes d’ajout des onglets APT

Dans l’onglet Dépôts, CAB MUST afficher pour les administrateurs le bouton « Ajouter un dépôt » immédiatement à gauche d’« Actualiser » dans l’en-tête. Le bouton MUST être désactivé si le catalogue APT est occupé et MUST ouvrir le parcours existant de création d’une source signée. Le formulaire d’ajout de paquet APT MUST apparaître uniquement dans l’onglet Paquets, pour les administrateurs.

#### Scenario: Ouvrir la création d’un dépôt APT

- **WHEN** un administrateur sélectionne l’onglet Dépôts avec le catalogue disponible puis active « Ajouter un dépôt »
- **THEN** CAB ouvre le dialogue de création de dépôt depuis l’en-tête
- **AND** le panneau Dépôts ne présente ni bouton « + » d’ajout ni formulaire d’ajout de paquet

#### Scenario: Inscrire un paquet APT

- **WHEN** un administrateur sélectionne l’onglet Paquets
- **THEN** CAB présente le formulaire avec le nom de l’application, le nom exact du paquet APT et les paquets liés
- **AND** l’en-tête ne présente pas le bouton « Ajouter un dépôt »

#### Scenario: Consulter APT en lecture seule

- **WHEN** un utilisateur sans droits d’administration ouvre les onglets APT
- **THEN** CAB masque les commandes d’ajout de dépôt et de paquet
