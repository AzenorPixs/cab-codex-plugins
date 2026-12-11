## MODIFIED Requirements

### Requirement: Navigation et composition du catalogue Actions

Un lancement depuis Actions MUST sélectionner un ou plusieurs prompts et peut sélectionner des mandats autorisés.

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

### Requirement: Version Markdown projetée et diffusée

CAB MUST stocker la version du Markdown actif dans PostgreSQL pour chaque action. CAB MUST diffuser les modifications de version par Electric et préserver le Markdown actif comme source de vérité.

#### Scenario: Modification de la version d’un document actif

- **WHEN** CAB projette une nouvelle version déclarée par le fichier Markdown
- **THEN** PostgreSQL enregistre la version et Electric l’actualise dans le tableau ouvert

### Requirement: Actions actives, inactives et supprimées

CAB MUST conserver le statut de chaque action en base et le diffuser via Electric. Le lancement MUST sélectionner uniquement des actions actives.

#### Scenario: Désactiver, supprimer ou restaurer

- **WHEN** une action active est désactivée
- **THEN** elle passe dans Inactifs et peut être activée ou supprimée après confirmation
- **AND** la suppression retire son contenu de la base et place le Markdown en corbeille avec une identité de statut Delete
- **AND** la fiche habituelle reste accessible en lecture seule depuis la corbeille, avec une restauration vers Inactifs

### Requirement: Export unique des familles d’actions

L’export MUST être accessible à /actions/export et la corbeille à /actions/trash. L’écran d’export MUST permettre de choisir les prompts, les mandats ou les deux, puis prévisualiser et appliquer l’écriture dans la destination de chaque famille. Les listes et fiches MUST utiliser cette page pour l’export. CAB MUST conserver indépendamment les deux destinations dans la configuration PostgreSQL de l’administrateur.

#### Scenario: Export conjoint des deux familles

- **WHEN** les deux familles sont sélectionnées
- **THEN** l’export utilise chacune des destinations configurées et conserve un aperçu des conflits avant l’écriture

#### Scenario: Valeurs par défaut et réglage historique

- **WHEN** l’administrateur ouvre l’export sans réglage de destination
- **THEN** CAB propose `exports/mandates` et `exports/prompts` sous la racine d’état CAB, normalement `/var/lib/cab`
- **AND** si un dossier commun historique existe, CAB propose ses sous-dossiers `mandates` et `prompts` sans déplacer les anciens fichiers

#### Scenario: Ouvrir la destination d’une famille

- **WHEN** l’administrateur active la commande d’ouverture d’une destination depuis la Debian du serveur CAB
- **THEN** CAB demande l’ouverture de cette destination dans Nautilus
- **AND** CAB crée le dossier par défaut s’il manque en appliquant les permissions existantes

#### Scenario: Lancement local et contrôle des accès

- **WHEN** le lanceur Debian reçoit le lien d’ouverture
- **THEN** il fait valider l’autorisation à usage unique par CAB via le socket local et ouvre le chemin validé dans la session graphique
- **AND** l’autorisation respecte les permissions du poste et l’accès administrateur GNOME pour le dossier d’état protégé

### Requirement: Édition depuis les tableaux Actions

Les tableaux Mandats et Prompts MUST donner accès à l’édition des métadonnées et au document Markdown de chaque action.

#### Scenario: Modifier les métadonnées

- **WHEN** le développeur ouvre la fenêtre des métadonnées
- **THEN** il peut éditer le libellé, le périmètre et la version
- **AND** la validation conserve les valeurs sur disque et rafraîchit la projection
- **AND** un changement concurrent est signalé avant écrasement

#### Scenario: Ouvrir la fiche

- **WHEN** le développeur active la commande de modification ou le lien Code
- **THEN** CAB ouvre la même fiche Markdown

### Requirement: Édition du Markdown par section

CAB MUST permettre de consulter et d’éditer les sections Markdown des actions, en appliquant les contrôles de version et de révision du catalogue.

#### Scenario: Naviguer dans la fiche

- **WHEN** le développeur ouvre un onglet
- **THEN** le corps de la section d’un prompt ou d’un mandat commence par sa ligne de titre Markdown source, suivie du texte propre à cette section, à chaque profondeur
- **AND** les blocs de code délimités restent du contenu

#### Scenario: Valider une section modifiée

- **WHEN** le développeur demande l’enregistrement du Markdown
- **THEN** une fenêtre propose la version modifiable et les commandes Valider et Annuler
- **AND** Valider enregistre la plage affichée, titre et texte compris, conserve les autres sections et publie le Markdown avec la version confirmée
- **AND** Annuler rétablit la section avant la saisie sans écrire le document

#### Scenario: Ouvrir une action supprimée

- **WHEN** la fiche est ouverte depuis la corbeille
- **THEN** les sections restent consultables en lecture seule avec leur titre source

### Requirement: Compteurs persistés du catalogue Actions

CAB MUST conserver le nombre de mots et le nombre estimé de tokens de chaque mandat et prompt dans PostgreSQL. Le traitement de fond MUST initialiser les entrées existantes et recalculer les compteurs après création ou modification d’une révision Markdown. Le flux Electric MUST actualiser les listes ouvertes.

#### Scenario: Consulter un catalogue existant

- **WHEN** l’utilisateur ouvre un tableau des mandats ou des prompts
- **THEN** la première réponse de liste fournit les compteurs disponibles en base

#### Scenario: Modifier un document

- **WHEN** un prompt ou un mandat est créé ou une révision Markdown est enregistrée
- **THEN** le traitement de fond recalcule les deux compteurs du document
- **AND** les tableaux ouverts se mettent à jour via Electric

### Requirement: Édition intégrale du Markdown des actions

CAB MUST permettre de consulter et d’éditer l’intégralité du Markdown d’une action. L’enregistrement MUST réutiliser les contrôles de version et de révision du catalogue.

#### Scenario: Modifier le document entier

- **WHEN** l’utilisateur ouvre un mandat ou prompt depuis son bouton et modifie le texte complet
- **THEN** il peut parcourir tout le Markdown et enregistrer sa modification

#### Scenario: Annuler la modification

- **WHEN** l’utilisateur clique sur Annuler
- **THEN** l’éditeur se ferme et la fiche conserve le document qui précédait cette ouverture

## ADDED Requirements

### Requirement: Apparence du catalogue Actions

La barre principale MUST présenter Actions avant Administration. Le
catalogue MUST reprendre la disposition de Projets, avec le titre latéral
Actions et le bouton + à gauche. Le corps MUST présenter les onglets
Accueil, Mandats et Prompts dans cet ordre. Le menu latéral MUST présenter
Export puis Corbeille.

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
- **THEN** la page distingue les champs de destination des mandats et des prompts
- **AND** une icône d’ouverture au nom accessible précède chaque champ
