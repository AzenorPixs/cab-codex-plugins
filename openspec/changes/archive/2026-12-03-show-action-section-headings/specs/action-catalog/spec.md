## MODIFIED Requirements

### Requirement: Édition du Markdown par section

La fiche MUST afficher le code et le libellé dans un titre de taille réduite. Elle MUST présenter Version, Mots et Tokens sur une ligne dédiée sans séparateur initial. Elle MUST présenter les titres ATX de niveaux 1 à 4 par rangées d’onglets hiérarchiques de largeur homogène, en abrégeant les titres longs à environ douze caractères et en conservant leur titre complet au survol.

#### Scenario: Naviguer dans la fiche

- **WHEN** le développeur ouvre un onglet
- **THEN** le corps de la section d’un prompt ou d’un mandat commence par sa ligne de titre Markdown source, suivie du texte propre à cette section, à chaque profondeur
- **AND** les blocs de code délimités restent du contenu
- **AND** l’éditeur exploite l’espace disponible et garde la commande d’enregistrement visible

#### Scenario: Valider une section modifiée

- **WHEN** le développeur demande l’enregistrement du Markdown
- **THEN** une fenêtre propose la version modifiable et les commandes Valider et Annuler
- **AND** Valider enregistre la plage affichée, titre et texte compris, conserve les autres sections et publie le Markdown avec la version confirmée
- **AND** Annuler rétablit la section avant la saisie sans écrire le document

#### Scenario: Ouvrir une action supprimée

- **WHEN** la fiche est ouverte depuis la corbeille
- **THEN** les sections restent consultables en lecture seule avec leur titre source
