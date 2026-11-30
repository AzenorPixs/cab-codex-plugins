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

La barre de menus MUST ouvrir la page Actions. Sa navigation latérale MUST présenter Accueil, Mandats et Prompts dans cet ordre. Les sous-pages MUST utiliser les tableaux usuels de CAB. Un lancement depuis Actions MUST sélectionner un ou plusieurs prompts et peut sélectionner des mandats autorisés.

#### Scenario: Conservation des révisions

- **WHEN** le RUN est cadré avec les actions sélectionnées
- **THEN** CAB conserve les contenus et empreintes effectivement retenus

### Requirement: Exporter les corpus et les révisions

CAB MUST permettre de choisir un dossier, de prévisualiser l’export d’une sélection ou d’un référentiel complet, puis d’appliquer les écritures confirmées. CAB MUST préserver les chemins relatifs et signaler les collisions avec les modifications de la destination.

#### Scenario: Retour vers le référentiel source

- **WHEN** le développeur choisit le dossier source et applique le diff prévisualisé
- **THEN** CAB écrit les révisions Markdown autorisées dans ce dossier
