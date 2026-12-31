## MODIFIED Requirements

### Requirement: Gestion des serveurs PostgreSQL dans DevOps

Sur Debian 13, CAB MUST gérer uniquement les serveurs PostgreSQL 16, 17, 18 et 19 dans son catalogue et afficher les majeures par ordre croissant. Le catalogue MUST regrouper les actions APT par majeure et la page Instances MUST identifier chaque cluster installé.

#### Scenario: Consulter les informations d’un bloc

- **WHEN** l’utilisateur consulte un bloc PostgreSQL
- **THEN** CAB présente sa source, le paquet APT, le binaire, la version complète, la licence et la ligne Instance(s) dans cet ordre. Instance(s) MUST afficher uniquement le nom cliquable du cluster. Les blocs MUST NOT afficher de lignes Serveur et Port
- **AND** le nom cliquable reprend la typographie et la couleur du lien Licence dans le même bloc
- **AND** APT ouvre le catalogue du moteur, la source ouvre son Overview et la licence ouvre la fiche PostgreSQL de CAB
- **AND** le bloc présente une colonne de libellés et une colonne de valeurs rapprochée. Le chemin du binaire reste sur une ligne

#### Scenario: Retirer une majeure du catalogue

- **WHEN** une majeure cesse d’être gérée dans le catalogue
- **THEN** CAB conserve les paquets locaux, données et reçus existants

#### Scenario: Consulter PostgreSQL 17

- **WHEN** Debian et PGDG fournissent PostgreSQL 17
- **THEN** les deux entrées du catalogue APT désignent leurs dépôts respectifs et chacune lie le paquet qui fournit le client psql versionné
- **AND** l’éditeur expose les sources disponibles et reflète la provenance observée, avec un état explicite si celle-ci est indéterminée

#### Scenario: Confirmer une installation

- **WHEN** un administrateur confirme l’ajout d’un cluster nommé
- **THEN** CAB MUST activer son dépôt si nécessaire, actualiser les index signés et installer via le moteur le paquet serveur, ses recommandations APT et ses paquets liés dans le catalogue
- **AND** CAB MUST vérifier le plan APT et demander une nouvelle confirmation si un plan déjà confirmé a changé
- **AND** CAB MUST créer et démarrer le cluster demandé et vérifier son identité et ses paramètres effectifs

#### Scenario: Changer la source de PostgreSQL 17

- **WHEN** un administrateur choisit l’autre source pour PostgreSQL 17 installé
- **THEN** CAB présente le plan comparant versions, provenance, paquets liés et clusters affectés
- **AND** après confirmation CAB effectue le remplacement admissible en conservant les chemins des clusters et vérifie leur remise en service et la provenance
- **AND** un retour de version requiert une confirmation dédiée et un plan compatible
- **AND** un même reçu ne déclenche pas une nouvelle mutation ni un redémarrage supplémentaire

#### Scenario: Actualiser les mises à jour PostgreSQL

- **WHEN** un administrateur actualise un bloc installé
- **THEN** CAB vérifie les candidats du dépôt suivi pour le serveur et ses paquets liés
- **AND** lorsque le plan contient une mise à jour, CAB accentue le bloc et propose un Overview depuis la bulle Mise à jour

#### Scenario: Protéger la présence du serveur PostgreSQL de CAB

- **GIVEN** une instance locale dessert le serveur et le port PostgreSQL configurés dans Administration / Base de données
- **WHEN** l’inventaire et le catalogue des paquets sont consultés
- **THEN** l’interrupteur de l’instance protège le service et ouvre un Overview indiquant que ce cluster héberge la base applicative CAB. Le catalogue ne propose pas de désinstaller le paquet serveur de sa majeure
- **AND** CAB MUST refuser le retrait de ce paquet avant tout effet, y compris depuis une autre entrée APT de la même majeure
- **AND** CAB MUST refuser l’arrêt de l’instance protégée et tout changement de source du paquet de sa majeure avant effet, y compris depuis un autre cluster de cette majeure
- **AND** le retrait d’une majeure indépendante reste soumis aux contrôles ordinaires

#### Scenario: Retirer le paquet serveur

- **WHEN** un administrateur confirme le retrait d’une version PostgreSQL admissible
- **THEN** CAB protège les clusters utilisés par CAB, exclut la purge et le retrait automatique et conserve les données et la configuration
- **AND** CAB conserve les informations observables sur les données du cluster après le retrait

#### Scenario: Consulter la documentation officielle

- **WHEN** l’utilisateur active le logo d’un bloc PostgreSQL
- **THEN** le lien MUST ouvrir la documentation officielle de la majeure du bloc
- **AND** CAB affiche le titre en surbrillance lorsque le paquet serveur est installé localement

#### Scenario: Éditer une variante dans le tableau APT

- **WHEN** un administrateur édite une ligne PostgreSQL
- **THEN** CAB MUST identifier la variante par sa clé de catalogue et permettre l’édition du libellé et des paquets liés additionnels
- **AND** le champ Paquets liés additionnels MUST être prérempli avec psql suivi des autres liens enregistrés
- **AND** CAB conserve le nom du paquet serveur, son dépôt et le lien obligatoire vers son paquet client versionné en traduisant l’alias psql
- **AND** l’enregistrement vérifie les révisions et laisse les opérations de paquets indépendantes

#### Scenario: Actualiser depuis une ligne PostgreSQL

- **WHEN** un administrateur actualise une variante dans le tableau APT
- **THEN** CAB MUST permettre le relevé que le paquet soit installé ou absent
- **AND** CAB actualise les index actifs et vérifie les versions des paquets liés
- **AND** CAB indique le dépôt inactif et réserve son activation à une confirmation distincte

### Requirement: Métadonnées des instances PostgreSQL dans DevOps

Le titre Instances MUST reprendre l’espace sous le menu horizontal des pages Projets. Les cartes MUST représenter les clusters installés. Un cluster arrêté MUST rester affiché pour pouvoir être redémarré. CAB MUST stocker en base les réglages et les observations par cluster. Le menu de cette rubrique et de ses fiches MUST proposer Maison vers /devops/database et un lien par cluster en ligne. Les liens MUST ouvrir les fiches par nom et distinguer les homonymes par leur majeure.

#### Scenario: Sélectionner une catégorie d’instances

- **WHEN** l’utilisateur ouvre ou recharge /devops/database
- **THEN** CAB MUST afficher sous le titre Instances les onglets Docker, MariaDB et PostgreSQL dans cet ordre, avec PostgreSQL sélectionné
- **AND** le panneau PostgreSQL MUST présenter les blocs des clusters existants, avec leurs liens et leurs actions
- **WHEN** l’utilisateur sélectionne Docker ou MariaDB à la souris ou au clavier
- **THEN** CAB MUST afficher « Inventaire non disponible » dans le panneau correspondant

#### Scenario: Consulter une instance

- **WHEN** l’utilisateur active un nom de cluster depuis un bloc ou le menu
- **THEN** CAB ouvre la fiche du cluster par une route dédiée, dont /devops/database/cab pour le cluster cab sur l’hôte
- **AND** CAB résout chaque cluster séparément. La route /devops/database/postgresql-17 MUST NOT ouvrir une fiche de cluster

#### Scenario: Installer avec des ports occupés

- **WHEN** un administrateur sélectionne Ajouter une instance de base de donnée
- **THEN** CAB MUST ouvrir un Overview proposant PostgreSQL 16, 17, 18 et 19, le type APT, le paquet déduit de la majeure, ses sources disponibles et le nom du cluster
- **AND** CAB MUST proposer 127.0.0.1 et le premier port disponible sur l’hôte à partir de 5432, par incréments de un
- **AND** le moteur MUST vérifier de nouveau le nom, l’adresse et la disponibilité du port avant l’effet

#### Scenario: Éditer l’adresse et le port

- **WHEN** l’administrateur active Éditer sur un bloc modifiable et confirme des réglages
- **THEN** CAB valide les valeurs, revérifie la disponibilité avant bascule et refuse un port occupé, y compris par Docker
- **AND** CAB vérifie le serveur et le port effectifs avant de confirmer l’application et rétablit les réglages précédents si le redémarrage échoue
#### Scenario: Afficher la commande Éditer sur les blocs d’instances

- **WHEN** un administrateur actionne l’interrupteur 0/1 d’une instance modifiable
- **THEN** CAB MUST démarrer ou arrêter le service systemd du cluster en conservant ses données et ses paquets
- **AND** chaque bloc MUST afficher Éditer. L’éditeur d’un paquet proposé par plusieurs dépôts MUST proposer un sélecteur Source avec les champs Serveur et Port
- **AND** un changement de Source MUST reprendre le parcours APT de changement de provenance. Le sélecteur MUST être grisé pour l’instance protégée et lorsque sa majeure ne peut pas changer de source

#### Scenario: Présenter le cluster utilisé par CAB dans la liste

- **WHEN** un utilisateur active Éditer sur le bloc du cluster utilisé par CAB
- **THEN** CAB MUST ouvrir l’Overview avec les réglages disponibles en lecture seule et Enregistrer grisé
- **AND** l’Overview MUST NOT émettre de demande de modification. Le bloc MUST NOT afficher de libellé de protection

#### Scenario: Consulter le cluster utilisé par CAB

- **WHEN** un utilisateur ouvre la fiche du cluster utilisé par CAB
- **THEN** CAB indique que l’instance est protégée et permet de consulter ses bases
- **AND** l’API MUST refuser toute mutation de ses réglages d’écoute et toute modification d’un rôle existant avant tout effet sur ce cluster. Les actions sur ses bases ordinaires suivent les scénarios d’édition et de suppression. La création d’une base et de son nouveau rôle dédié suit le scénario de création
