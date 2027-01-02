## MODIFIED Requirements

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

#### Scenario: Aligner la largeur des cartes d’instances sur les blocs standard

- **WHEN** le panneau PostgreSQL affiche une ou plusieurs instances
- **THEN** les cartes MUST suivre la même grille et les mêmes règles de largeur que les blocs de la fiche Projet, pour une largeur disponible et un nombre de blocs équivalents
- **AND** la grille MUST appliquer les réglages de largeur minimale, d’espacement, de nombre maximal par ligne et d’empilement du profil actif
