## MODIFIED Requirements

### Requirement: Métadonnées des instances PostgreSQL dans DevOps

Le titre Instances MUST reprendre l’espace sous le menu horizontal des pages Projets. Les blocs non installés MUST reprendre le rendu noir et blanc des blocs Forges. CAB MUST stocker en base les réglages et les observations par cluster. Le menu de cette rubrique et de ses fiches MUST proposer Maison vers /devops/database et un lien par cluster en ligne. Les liens MUST ouvrir les fiches par nom et distinguer les homonymes par leur majeure.

#### Scenario: Sélectionner une catégorie d’instances

- **WHEN** l’utilisateur ouvre ou recharge /devops/database
- **THEN** CAB MUST afficher sous le titre Instances les onglets Docker, MariaDB et PostgreSQL dans cet ordre, avec PostgreSQL sélectionné
- **AND** le panneau PostgreSQL MUST présenter le catalogue et les blocs existants, avec leurs liens et leurs actions
- **WHEN** l’utilisateur sélectionne Docker ou MariaDB à la souris ou au clavier
- **THEN** CAB MUST afficher « Inventaire non disponible » dans le panneau correspondant

#### Scenario: Consulter une instance

- **WHEN** l’utilisateur active un nom de cluster depuis un bloc ou le menu
- **THEN** CAB ouvre la fiche du cluster par une route dédiée, dont /devops/database/cab pour le cluster cab sur l’hôte
- **AND** CAB résout chaque cluster séparément. La route /devops/database/postgresql-17 MUST NOT ouvrir une fiche de cluster

#### Scenario: Installer avec des ports occupés

- **WHEN** l’administrateur installe une instance PostgreSQL
- **THEN** CAB utilise 127.0.0.1 et le premier port disponible sur l’hôte à partir de 5432, par incréments de un

#### Scenario: Éditer l’adresse et le port

- **WHEN** l’administrateur active Éditer sur un bloc modifiable et confirme des réglages
- **THEN** CAB valide les valeurs, revérifie la disponibilité avant bascule et refuse un port occupé, y compris par Docker
- **AND** CAB vérifie le serveur et le port effectifs avant de confirmer l’application et rétablit les réglages précédents si le redémarrage échoue
#### Scenario: Afficher la commande Éditer sur les blocs d’instances

- **WHEN** un utilisateur consulte les blocs d’instances
- **THEN** chaque bloc MUST afficher le bouton Éditer. Le bouton MUST être grisé pour un bloc sans instance disponible

#### Scenario: Présenter le cluster utilisé par CAB dans la liste

- **WHEN** un utilisateur active Éditer sur le bloc du cluster utilisé par CAB
- **THEN** CAB MUST ouvrir l’Overview avec les réglages disponibles en lecture seule et Enregistrer grisé
- **AND** l’Overview MUST NOT émettre de demande de modification. Le bloc MUST NOT afficher de libellé de protection

#### Scenario: Consulter le cluster utilisé par CAB

- **WHEN** un utilisateur ouvre la fiche du cluster utilisé par CAB
- **THEN** CAB indique que l’instance est protégée et permet de consulter ses bases
- **AND** l’API MUST refuser toute mutation de ses réglages d’écoute ou de ses rôles et toute suppression de base avant tout effet sur ce cluster

### Requirement: Bases et utilisateurs d’une instance PostgreSQL

La fiche du cluster MUST avoir pour titre Base de données et afficher une ligne par base dans le tableau Nom, Utilisateur(s), Chemin, Taille, Devops et Actions. Chemin MUST indiquer les chemins propres à la base dans ses tablespaces. Taille MUST indiquer sa taille mesurée. Sur le cluster utilisé par CAB, les identifiants des rôles MUST être présentés en lecture seule.

#### Scenario: Consulter deux bases du même cluster

- **WHEN** le cluster héberge plusieurs bases ou une base utilise un tablespace distinct
- **THEN** chaque ligne affiche ses propres chemins et sa propre taille

#### Scenario: Identifier les utilisateurs qui ont des droits sur la base

- **WHEN** un utilisateur consulte le tableau des bases
- **THEN** la colonne Utilisateur(s) MUST afficher le propriétaire s’il peut se connecter et les rôles de connexion qui détiennent CONNECT, CREATE ou TEMPORARY directement ou par héritage sur cette base
- **AND** un droit dû uniquement à PUBLIC ou au statut de superutilisateur MUST NOT suffire à afficher le rôle
- **AND** la liste MUST être actualisée après un octroi ou une révocation

#### Scenario: Gérer les droits d’une base

- **WHEN** un administrateur ouvre Éditer sur une ligne, y compris pour un modèle ou une base du cluster utilisé par CAB
- **THEN** l’Overview affiche les droits directs et hérités et permet l’octroi ou la révocation des droits modifiables sur cette base
- **AND** la révocation préserve le rôle PostgreSQL et ses droits sur les autres bases
- **AND** l’Overview MUST permettre de choisir un rôle de connexion qui n’a encore aucun droit spécifique
- **AND** l’API MUST refuser une révocation qui retirerait un droit nécessaire au compte applicatif de CAB, y compris un droit hérité

#### Scenario: Autoriser une base pour les tests DevOps

- **WHEN** un administrateur ouvre Éditer sur une base ordinaire d’un cluster modifiable
- **THEN** l’Overview permet d’enregistrer le drapeau Devops de cette base
- **AND** le tableau affiche une coche verte avec un libellé accessible lorsque le drapeau est actif et un tiret blanc dans le cas contraire
- **AND** une base sans drapeau enregistré est considérée comme inactive

#### Scenario: Éditer un utilisateur

- **WHEN** un administrateur active un utilisateur dans la colonne Utilisateur(s) ou dans l’Overview d’édition d’un cluster modifiable
- **THEN** CAB affiche son identifiant et permet de modifier l’identifiant ou de remplacer le mot de passe du rôle
- **AND** le renommage conserve les droits, le champ du nouveau mot de passe est vide et masqué et l’Overview indique la portée sur l’instance
- **AND** CAB exclut le mot de passe des réponses, de sa projection et de ses traces

#### Scenario: Supprimer une base ordinaire

- **WHEN** un administrateur confirme la suppression d’une base ordinaire dans un Overview identifiant la base et son instance
- **THEN** CAB vérifie l’identité de la base avant de la supprimer et actualise le tableau après succès
- **AND** une annulation ou un refus de PostgreSQL conserve la base

#### Scenario: Protéger les bases de maintenance ou utilisées par CAB

- **WHEN** le tableau présente une base du cluster utilisé par CAB, la base postgres ou une base modèle PostgreSQL
- **THEN** la corbeille grisée est désactivée et indique que la base est protégée
- **AND** l’API MUST refuser la suppression avant toute opération destructive
