## MODIFIED Requirements

### Requirement: Administration par sections et menus latéraux

Projets MUST disposer d’un menu latéral au bord gauche, sans marge extérieure. L’administration MUST proposer ses sections sous les routes /administration/agents, /administration/database, /administration/binaries, /administration/git, /administration/interface, /administration/update, /administration/projects et /administration/web-server. /administration/database MUST permettre d’accéder aux paramètres de base de données.

#### Scenario: Navigation entre paramètres
- **WHEN** l’administrateur sélectionne une section dans la barre gauche
- **THEN** la route anglaise correspondante affiche ses seuls paramètres et le menu reste visible

### Requirement: Administration sans chemin de configuration technique

Le stockage et les droits de la configuration de CAB MUST rester identiques en parcourant les sous-pages Administration et pendant la modification de leurs réglages.

#### Scenario: Navigation dans l’administration

- **WHEN** une sous-page Administration est ouverte
- **THEN** ses réglages restent utilisables dans la limite des droits de la session

## ADDED Requirements

### Requirement: Apparence de l’administration CAB

Administration MUST conserver le lien du bandeau commun et le menu latéral
au bord gauche, sans marge extérieure. Le menu MUST porter le titre
Administration et présenter Agents, Base de données, Binaires, Git,
Interface, Mise à jour, Projets et Serveur Web dans l’ordre déclaré. La
section courante MUST être identifiable. Les sous-pages MUST NOT afficher
la mention du chemin de configuration `/etc/cab/cab.json`.

#### Scenario: Consulter l’accueil Administration

- **WHEN** un utilisateur ouvre `/administration`
- **THEN** le menu latéral reste visible avec son titre Administration
- **AND** le corps de la page MUST NOT afficher le titre principal « Administration »
- **AND** le bloc Binaires porte un titre cliquable et affiche Actifs à gauche et Inactifs à droite avec des couleurs distinctes
- **AND** les liens des compteurs ouvrent leurs onglets respectifs

#### Scenario: Consulter les listes de binaires

- **WHEN** un administrateur ouvre Binaires
- **THEN** les onglets Actifs et Inactifs ont une présentation commune et la navigation de tableau suit les réglages administratifs partagés
- **AND** l’échelle de police s’applique après la taille de référence aux en-têtes, aux valeurs et aux chemins
- **AND** la taille par défaut avant mise à l’échelle est de 20 px pour les en-têtes et les valeurs, et de 19 px pour les chemins d’exécutables
- **AND** la hauteur des lignes et l’interligne restent réglés séparément de la taille des caractères

#### Scenario: Consulter les réglages des agents et de l’interface

- **WHEN** un administrateur ouvre Agents ou Interface dans Administration
- **THEN** les réglages Agents présentent les états et informations MCP avec les agents concernés, ainsi que les rappels et la complétion dans des blocs adaptés à la largeur
- **AND** Interface présente les réglages généraux et les profils de résolution, avec leurs valeurs effectives et les commandes de personnalisation

#### Scenario: Consulter les autres sections

- **WHEN** un administrateur choisit Mise à jour, Git, Projets, Base de données ou Serveur Web
- **THEN** Mise à jour présente les versions locale et distante et la commande manuelle
- **AND** Git et Projets présentent leurs réglages et états propres à la section, dont les associations de comptes dans Projets
- **AND** Base de données présente ses paramètres avec les champs sensibles masqués
- **AND** Serveur Web présente les paramètres d’écoute dans Réseau et l’indication de redémarrage quand elle est requise
