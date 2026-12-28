## MODIFIED Requirements

### Requirement: Gestion des serveurs PostgreSQL dans DevOps

Sur Debian 13, CAB MUST gérer uniquement les serveurs PostgreSQL 16, 17, 18 et 19 dans son catalogue et afficher les majeures par ordre croissant. Le catalogue MUST regrouper les actions APT par majeure et la page Instances MUST identifier chaque cluster installé.

#### Scenario: Consulter les informations d’un bloc

- **WHEN** l’utilisateur consulte un bloc PostgreSQL
- **THEN** CAB présente sa source, le paquet APT, le binaire, la version complète, la licence et la ligne Instance(s) dans cet ordre. Instance(s) MUST afficher uniquement le nom cliquable du cluster, ou un tiret si le bloc ne correspond à aucun cluster. Les blocs MUST NOT afficher de lignes Serveur et Port
- **AND** APT ouvre le catalogue du moteur, la source ouvre son Overview et la licence ouvre la fiche PostgreSQL de CAB
- **AND** le bloc présente une colonne de libellés et une colonne de valeurs rapprochée. Le chemin du binaire reste sur une ligne

#### Scenario: Retirer une majeure du catalogue

- **WHEN** une majeure cesse d’être gérée dans le catalogue
- **THEN** CAB conserve les paquets locaux, données et reçus existants

#### Scenario: Consulter PostgreSQL 17

- **WHEN** Debian et PGDG fournissent PostgreSQL 17
- **THEN** CAB affiche un bloc unique avec une bascule Debian/PGDG à côté de l’interrupteur de présence
- **AND** les deux entrées du catalogue APT désignent leurs dépôts respectifs et chacune lie le paquet qui fournit le client psql versionné
- **AND** la bascule est initialisée à Debian à l’état absent et reflète la provenance observée après installation, avec un état explicite si celle-ci est indéterminée

#### Scenario: Confirmer une installation

- **WHEN** un administrateur confirme l’installation depuis le bloc
- **THEN** CAB active le dépôt sélectionné si nécessaire, actualise les index signés et installe le paquet cible et les liens avec leurs recommandations
- **AND** CAB demande confirmation du nouveau plan si les effets diffèrent du plan confirmé
- **AND** l’interrupteur converge vers l’état dpkg vérifié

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

Le titre Instances MUST reprendre l’espace sous le menu horizontal des pages Projets. Les blocs non installés MUST reprendre le rendu noir et blanc des blocs Forges. CAB MUST stocker en base les réglages et les observations par cluster. Le menu de cette rubrique et de ses fiches MUST proposer Maison vers /devops/database et un lien par cluster en ligne. Les liens MUST ouvrir les fiches par nom et distinguer les homonymes par leur majeure.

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
#### Scenario: Consulter le cluster utilisé par CAB

- **WHEN** un utilisateur consulte le cluster utilisé par CAB
- **THEN** CAB indique que l’instance est protégée et permet de consulter ses bases
- **AND** l’API MUST refuser toute mutation de ses réglages d’écoute, des droits de ses bases ou de ses rôles, avant tout effet sur ce cluster

### Requirement: Bases et utilisateurs d’une instance PostgreSQL

La fiche du cluster MUST avoir pour titre Base de données et afficher un bloc par base nommée. Chaque bloc MUST afficher Utilisateur(s), Donnée et Taille. Sur le cluster utilisé par CAB, les bases et les utilisateurs MUST être présentés en lecture seule. Donnée MUST indiquer les chemins propres à la base dans ses tablespaces et Taille MUST indiquer sa taille mesurée.

#### Scenario: Consulter deux bases du même cluster

- **WHEN** le cluster héberge plusieurs bases ou une base utilise un tablespace distinct
- **THEN** chaque bloc affiche ses propres chemins et sa propre taille

#### Scenario: Gérer les droits d’une base

- **WHEN** un administrateur ouvre Éditer sur le bloc d’une base d’un cluster modifiable
- **THEN** CAB affiche les droits directs et hérités et permet l’octroi ou la révocation des droits modifiables sur cette base
- **AND** la révocation préserve le rôle PostgreSQL et ses droits sur les autres bases

#### Scenario: Éditer un utilisateur

- **WHEN** un administrateur active un utilisateur dans la ligne Utilisateur(s) d’un cluster modifiable
- **THEN** CAB affiche son identifiant et permet de modifier l’identifiant ou de remplacer le mot de passe du rôle
- **AND** le renommage conserve les droits, le champ du nouveau mot de passe est vide et masqué et l’Overview indique la portée sur l’instance
- **AND** CAB exclut le mot de passe des réponses, de sa projection et de ses traces
