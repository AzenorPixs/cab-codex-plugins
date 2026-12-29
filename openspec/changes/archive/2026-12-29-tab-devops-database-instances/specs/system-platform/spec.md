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
- **AND** l’API MUST refuser toute mutation de ses réglages d’écoute, des droits de ses bases ou de ses rôles, avant tout effet sur ce cluster
