## ADDED Requirements

### Requirement: Compteurs persistés du catalogue Actions

CAB MUST conserver le nombre de mots et le nombre estimé de tokens de chaque mandat et prompt dans PostgreSQL et les afficher dans les colonnes Mots et Tokens des tableaux. Le traitement de fond MUST initialiser les entrées existantes et recalculer les compteurs après création ou modification d’une révision Markdown. Le flux Electric MUST actualiser les listes ouvertes.

#### Scenario: Consulter un catalogue existant

- **WHEN** l’utilisateur ouvre un tableau des mandats ou des prompts
- **THEN** les colonnes Mots et Tokens affichent les valeurs disponibles en base dans la première réponse de liste

#### Scenario: Modifier un document

- **WHEN** un prompt ou un mandat est créé ou une révision Markdown est enregistrée
- **THEN** le traitement de fond recalcule les deux compteurs du document
- **AND** les tableaux ouverts se mettent à jour via Electric

### Requirement: Édition intégrale du Markdown des actions

La fiche MUST proposer avant les onglets un bouton « Ouvrir » suivi du code de l’action. L’éditeur intégral MUST occuper l’espace disponible avec défilement vertical du contenu si nécessaire et les commandes Modifier et Annuler en bas. L’enregistrement MUST réutiliser les contrôles de version et de révision du catalogue.

#### Scenario: Modifier le document entier

- **WHEN** l’utilisateur ouvre un mandat ou prompt depuis son bouton et modifie le texte complet
- **THEN** il peut parcourir tout le Markdown et enregistrer sa modification depuis le bas de l’éditeur

#### Scenario: Annuler la modification

- **WHEN** l’utilisateur clique sur Annuler
- **THEN** l’éditeur se ferme et la fiche conserve le document qui précédait cette ouverture

## MODIFIED Requirements

### Requirement: Édition du Markdown par section

La fiche MUST afficher le code et le libellé dans un titre de taille réduite. Elle MUST présenter Version, Mots et Tokens sur une ligne dédiée sans séparateur initial. Elle MUST présenter les titres ATX de niveaux 1 à 4 par rangées d’onglets hiérarchiques de largeur homogène, en abrégeant les titres longs à environ douze caractères et en conservant leur titre complet au survol.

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
