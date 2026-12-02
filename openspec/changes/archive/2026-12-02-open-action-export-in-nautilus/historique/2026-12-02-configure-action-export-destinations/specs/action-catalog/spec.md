## MODIFIED Requirements

### Requirement: Exporter les corpus et les révisions

CAB MUST permettre de choisir la destination de chaque famille, de prévisualiser l’export d’une sélection ou d’un référentiel complet, puis d’appliquer les écritures confirmées. CAB MUST préserver les chemins relatifs et signaler les collisions avec les modifications de la destination. CAB MUST lier la confirmation à la famille et à la destination prévisualisées.

#### Scenario: Retour vers le référentiel source

- **WHEN** le développeur choisit le dossier source de la famille et applique le diff prévisualisé
- **THEN** CAB écrit les révisions Markdown autorisées dans ce dossier

### Requirement: Export unique des familles d’actions

Le menu latéral MUST présenter Export puis Corbeille. L’export MUST être accessible à /actions/export et la corbeille à /actions/trash. L’écran d’export MUST permettre de choisir les prompts, les mandats ou les deux, puis prévisualiser et appliquer l’écriture dans la destination de chaque famille. Les listes et fiches MUST utiliser cette page pour l’export. CAB MUST conserver indépendamment les deux destinations dans la configuration PostgreSQL de l’administrateur.

#### Scenario: Export conjoint des deux familles

- **WHEN** les deux familles sont sélectionnées
- **THEN** l’export utilise chacune des destinations configurées et conserve un aperçu des conflits avant l’écriture

#### Scenario: Valeurs par défaut et réglage historique

- **WHEN** l’administrateur ouvre l’export sans réglage de destination
- **THEN** CAB propose `exports/mandates` et `exports/prompts` sous la racine d’état CAB, normalement `/var/lib/cab`
- **AND** si un dossier commun historique existe, CAB propose ses sous-dossiers `mandates` et `prompts` sans déplacer les anciens fichiers

#### Scenario: Ouvrir la destination d’une famille

- **WHEN** l’administrateur active l’icône qui précède un champ de destination
- **THEN** CAB ouvre l’explorateur intégré de cette destination avec un nom accessible pour la commande
- **AND** la vue en lecture seule est limitée aux fichiers de cette famille et respecte les contrôles d’accès aux chemins d’export
