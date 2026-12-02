## MODIFIED Requirements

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

- **WHEN** l’administrateur active l’icône qui précède un champ de destination depuis la Debian du serveur CAB
- **THEN** CAB demande l’ouverture de cette destination dans Nautilus avec un nom accessible pour la commande
- **AND** CAB crée le dossier par défaut s’il manque en appliquant les permissions existantes

#### Scenario: Lancement local et contrôle des accès

- **WHEN** le lanceur Debian reçoit le lien d’ouverture
- **THEN** il fait valider l’autorisation à usage unique par CAB via le socket local et ouvre le chemin validé dans la session graphique
- **AND** l’autorisation respecte les permissions du poste et l’accès administrateur GNOME pour le dossier d’état protégé
