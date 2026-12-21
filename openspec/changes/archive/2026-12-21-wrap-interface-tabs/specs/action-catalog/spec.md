## MODIFIED Requirements

### Requirement: Apparence du catalogue Actions

La barre principale MUST présenter Actions avant Administration. Le
catalogue MUST reprendre la disposition de Projets, avec le titre latéral
Actions et le bouton + à gauche. Le corps MUST présenter les onglets
Accueil, Mandats et Prompts dans cet ordre. Le menu latéral MUST présenter Corbeille.

#### Scenario: Consulter l’accueil Actions

- **WHEN** le développeur ouvre `/actions`
- **THEN** le formulaire de composition est affiché sous la navigation
- **AND** le corps de l’accueil MUST NOT afficher de titre principal « Actions »

#### Scenario: Consulter les listes Mandats et Prompts

- **WHEN** le développeur ouvre le tableau d’une famille
- **THEN** CAB présente les onglets Actifs et Inactifs et les tableaux usuels de CAB avec le style des onglets et des liens RUN des tableaux Sessions
- **AND** les tableaux affichent les colonnes Version, Mots et Tokens, avec un tiret quand la version manque
- **AND** chaque ligne présente les commandes iconographiques « Éditer les métadonnées » et « Modifier Mandat » ou « Modifier Prompts », avec un nom accessible et une indication au survol
- **AND** les commandes de statut correspondant à l’état de l’action restent accessibles

#### Scenario: Consulter et éditer une fiche Markdown

- **WHEN** le développeur ouvre la fiche d’un mandat ou d’un prompt
- **THEN** le code et le libellé apparaissent ensemble dans un titre de taille réduite et Version, Mots et Tokens figurent sur une ligne dédiée sans séparateur initial
- **AND** les titres ATX de niveaux 1 à 4 sont présentés par rangées d’onglets hiérarchiques de largeur homogène, avec les titres longs abrégés à environ douze caractères et visibles en entier au survol
- **AND** les onglets de chaque niveau occupent plusieurs rangées si la largeur du panneau est insuffisante
- **AND** l’éditeur de section affiche la ligne du titre Markdown source, exploite l’espace disponible et garde la commande d’enregistrement visible
- **AND** le bouton « Ouvrir » suivi du code de l’action précède les onglets
- **AND** l’éditeur intégral occupe l’espace disponible, permet le défilement vertical si nécessaire et présente Modifier et Annuler en bas

#### Scenario: Consulter la page Export

- **WHEN** l’administrateur ouvre l’export des actions
- **THEN** la colonne gauche d’Administration sélectionne Export et le formulaire distingue les trois destinations
- **AND** une icône d’ouverture au nom accessible précède chaque champ
