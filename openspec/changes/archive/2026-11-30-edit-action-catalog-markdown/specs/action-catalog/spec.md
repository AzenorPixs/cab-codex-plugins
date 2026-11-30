## ADDED Requirements

### Requirement: Édition depuis les tableaux Actions

Les tableaux Mandats et Prompts MUST reprendre le style des onglets et des liens RUN des tableaux Sessions. Chaque ligne MUST proposer les commandes iconographiques « Éditer les métadonnées » et « Modifier Mandat » ou « Modifier Prompts », avec un nom accessible et une indication au survol.

#### Scenario: Modifier les métadonnées

- **WHEN** le développeur ouvre la fenêtre des métadonnées
- **THEN** il peut éditer le libellé, le périmètre et la version
- **AND** la validation conserve les valeurs sur disque et rafraîchit la projection
- **AND** un changement concurrent est signalé avant écrasement

#### Scenario: Ouvrir la fiche

- **WHEN** le développeur active l’icône Modifier ou le lien Code
- **THEN** CAB ouvre la même fiche Markdown

### Requirement: Édition du Markdown par section

La fiche MUST afficher le code, le libellé, la version, le nombre de mots et le nombre estimé de tokens sur une seule ligne lorsque l’espace le permet. Elle MUST présenter les titres ATX de niveaux 1 à 4 par rangées d’onglets hiérarchiques de largeur homogène, en abrégeant les titres longs à environ douze caractères et en conservant leur titre complet au survol.

#### Scenario: Naviguer dans la fiche

- **WHEN** le développeur ouvre un onglet
- **THEN** les blocs de code délimités restent du contenu
- **AND** l’éditeur exploite l’espace disponible et garde la commande d’enregistrement visible

#### Scenario: Valider une section modifiée

- **WHEN** le développeur demande l’enregistrement du Markdown
- **THEN** une fenêtre propose la version modifiable et les commandes Valider et Annuler
- **AND** Valider conserve les autres sections et publie le Markdown avec la version confirmée
- **AND** Annuler rétablit la section avant la saisie sans écrire le document

#### Scenario: Ouvrir une action supprimée

- **WHEN** la fiche est ouverte depuis la corbeille
- **THEN** les sections restent consultables en lecture seule
