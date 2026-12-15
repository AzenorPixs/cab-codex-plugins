## MODIFIED Requirements

### Requirement: Export unique des familles d’actions

L’export MUST se trouver à `/administration/export`. Les accès existants et l’ancienne adresse MUST mener à cette page. La corbeille MUST rester à `/actions/trash`. CAB MUST permettre de sélectionner et de prévisualiser une ou plusieurs des trois familles, puis d’appliquer l’export dans leurs dossiers. Les destinations MUST être conservées indépendamment dans PostgreSQL pour chaque administrateur.

#### Scenario: Export conjoint des deux familles

- **WHEN** plusieurs familles sont sélectionnées
- **THEN** l’export utilise chacune des destinations configurées et présente les conflits avant l’écriture

#### Scenario: Valeurs par défaut et réglage historique

- **WHEN** l’administrateur ouvre l’export sans réglage de destination
- **THEN** CAB propose `exports/mandates` et `exports/prompts` sous la racine d’état CAB
- **AND** CAB propose `integrations/templates` sous la racine du projet CAB enregistré si ce dossier existe et est autorisé, ou `exports/templates` sous la racine d’état CAB
- **AND** si un dossier commun historique existe, CAB propose ses sous-dossiers `mandates` et `prompts` sans déplacer les anciens fichiers
- **AND** les destinations individuelles déjà enregistrées sont reprises

#### Scenario: Ouvrir la destination d’une famille

- **WHEN** l’administrateur active la commande d’ouverture d’une destination depuis la Debian du serveur CAB
- **THEN** CAB demande l’ouverture de cette destination dans Nautilus
- **AND** CAB crée le dossier par défaut s’il manque en appliquant les permissions existantes

#### Scenario: Lancement local et contrôle des accès

- **WHEN** le lanceur Debian reçoit le lien d’ouverture
- **THEN** il fait valider l’autorisation à usage unique par CAB via le socket local et ouvre le chemin validé dans la session graphique
- **AND** l’autorisation respecte les permissions du poste et l’accès administrateur GNOME pour le dossier d’état protégé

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
- **AND** l’éditeur de section affiche la ligne du titre Markdown source, exploite l’espace disponible et garde la commande d’enregistrement visible
- **AND** le bouton « Ouvrir » suivi du code de l’action précède les onglets
- **AND** l’éditeur intégral occupe l’espace disponible, permet le défilement vertical si nécessaire et présente Modifier et Annuler en bas

#### Scenario: Consulter la page Export

- **WHEN** l’administrateur ouvre l’export des actions
- **THEN** la colonne gauche d’Administration sélectionne Export et le formulaire distingue les trois destinations
- **AND** une icône d’ouverture au nom accessible précède chaque champ
