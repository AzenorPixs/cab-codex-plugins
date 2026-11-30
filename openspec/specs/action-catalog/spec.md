# action-catalog Specification

## Purpose

Le catalogue Actions réunit les prompts et mandats de CAB. Il permet au développeur de consulter, réviser et exporter leur Markdown, puis de composer le cadrage d’un RUN à partir des révisions retenues.

## Requirements

### Requirement: Référentiels Markdown distribués

CAB MUST installer les répertoires prompts et mandats avec leur INDEX.md et leurs fichiers Markdown dans /usr/share/cab. CAB MUST conserver les copies actives sous son répertoire d’état.

#### Scenario: Mise à jour Debian

- **WHEN** le paquet remplace le corpus livré
- **THEN** les éditions des copies actives restent disponibles

### Requirement: Projection et édition des fichiers actifs

CAB MUST projeter chaque fichier Markdown actif et son SHA-256 en PostgreSQL. Le catalogue actions MUST distinguer les types prompt et mandat. Une édition depuis CAB MUST publier le fichier avant de rafraîchir sa projection.

#### Scenario: Conflit avec un éditeur local

- **WHEN** le Markdown sur disque a changé depuis l’ouverture dans CAB
- **THEN** CAB utilise le fichier actuel et signale le conflit à l’éditeur

### Requirement: Navigation et composition du catalogue Actions

La barre principale MUST présenter Actions avant Administration. La page Actions MUST reprendre la disposition de Projets, avec le titre Actions et le bouton + à gauche et le menu Accueil, Mandats, Prompts dans cet ordre dans le corps. Les listes MUST utiliser les tableaux usuels de CAB. Un lancement depuis Actions MUST sélectionner un ou plusieurs prompts et peut sélectionner des mandats autorisés.

#### Scenario: Conservation des révisions

- **WHEN** le RUN est cadré avec les actions sélectionnées
- **THEN** CAB conserve les contenus et empreintes effectivement retenus

#### Scenario: Consulter une fiche

- **WHEN** le développeur clique sur le code d’un prompt ou d’un mandat
- **THEN** CAB ouvre sa fiche à une URL anglaise sous /actions/prompts ou /actions/mandates

#### Scenario: Créer une action

- **WHEN** le développeur ouvre le bouton +
- **THEN** CAB ouvre /actions/add et propose la création d’un prompt ou d’un mandat
- **AND** la création réussie ouvre la fiche de l’action

### Requirement: Exporter les corpus et les révisions

CAB MUST permettre de choisir un dossier, de prévisualiser l’export d’une sélection ou d’un référentiel complet, puis d’appliquer les écritures confirmées. CAB MUST préserver les chemins relatifs et signaler les collisions avec les modifications de la destination.

#### Scenario: Retour vers le référentiel source

- **WHEN** le développeur choisit le dossier source et applique le diff prévisualisé
- **THEN** CAB écrit les révisions Markdown autorisées dans ce dossier

### Requirement: Version Markdown projetée et diffusée

CAB MUST stocker la version du Markdown actif dans PostgreSQL pour chaque action et afficher la colonne Version dans les deux tableaux. Une version absente MUST être affichée par un tiret. CAB MUST diffuser les modifications de version par Electric et préserver le Markdown actif comme source de vérité.

#### Scenario: Modification de la version d’un document actif

- **WHEN** CAB projette une nouvelle version déclarée par le fichier Markdown
- **THEN** PostgreSQL enregistre la version et Electric l’actualise dans le tableau ouvert
