## MODIFIED Requirements

### Requirement: Gestion des serveurs PostgreSQL dans DevOps

Sur Debian 13, CAB MUST gérer uniquement les serveurs PostgreSQL 16, 17, 18 et 19 dans son catalogue et afficher les majeures par ordre croissant. Le catalogue MUST regrouper les actions APT par majeure et la page Instances MUST identifier chaque cluster installé.

#### Scenario: Consulter les informations d’un bloc

- **WHEN** l’utilisateur consulte un bloc PostgreSQL
- **THEN** CAB présente sa source, le paquet APT, le binaire, la version complète, la licence et la ligne Instance(s) dans cet ordre. Instance(s) MUST afficher uniquement le nom cliquable du cluster, ou un tiret si le bloc ne correspond à aucun cluster. Les blocs MUST NOT afficher de lignes Serveur et Port
- **AND** le nom cliquable reprend la typographie et la couleur du lien Licence dans le même bloc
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

#### Scenario: Protéger la présence du serveur PostgreSQL de CAB

- **GIVEN** une instance locale dessert le serveur et le port PostgreSQL configurés dans Administration / Base de données
- **WHEN** l’inventaire et le catalogue des paquets sont consultés
- **THEN** le bloc de cette instance affiche son interrupteur 0/1 grisé sur 1 et le catalogue ne propose pas de désinstaller le paquet serveur de sa majeure
- **AND** CAB MUST refuser le retrait de ce paquet avant tout effet, y compris depuis une autre entrée APT de la même majeure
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
