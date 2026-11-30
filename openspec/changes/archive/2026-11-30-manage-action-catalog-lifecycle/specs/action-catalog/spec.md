## ADDED Requirements

### Requirement: Versions à trois composantes

Le référentiel distribué et les documents déjà présents dans CAB MUST être initialisés à la version 0.0.1. Les versions suivantes MUST suivre le format numérique x.y.z. Le Markdown actif reste la source de vérité.

#### Scenario: Initialisation sur une installation existante

- **WHEN** la version du catalogue est réinitialisée
- **THEN** CAB met à jour la déclaration de version des fichiers existants sans remplacer leur autre contenu

### Requirement: Actions actives, inactives et supprimées

CAB MUST conserver le statut de chaque action en base et le diffuser via Electric. Les tableaux Mandats et Prompts MUST afficher des onglets Actifs et Inactifs. Le lancement MUST sélectionner uniquement des actions actives.

#### Scenario: Désactiver, supprimer ou restaurer

- **WHEN** une action active est désactivée
- **THEN** elle passe dans Inactifs et peut être activée ou supprimée après confirmation
- **AND** la suppression retire son contenu de la base et place le Markdown en corbeille avec une identité de statut Delete
- **AND** la fiche habituelle reste accessible en lecture seule depuis la corbeille, avec une restauration vers Inactifs

### Requirement: Export unique des familles d’actions

Le menu latéral MUST présenter Export puis Corbeille. L’export MUST être accessible à /actions/export et la corbeille à /actions/trash. L’écran d’export MUST permettre de choisir les prompts, les mandats ou les deux, puis prévisualiser et appliquer l’écriture dans le dossier désigné. Les listes et fiches MUST utiliser cette page pour l’export.

#### Scenario: Export conjoint des deux familles

- **WHEN** les deux familles sont sélectionnées
- **THEN** l’export sépare leurs chemins dans les dossiers prompts et mandates et conserve un aperçu des conflits avant l’écriture
