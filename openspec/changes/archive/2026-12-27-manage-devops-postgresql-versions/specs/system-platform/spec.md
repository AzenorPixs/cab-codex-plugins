## ADDED Requirements

### Requirement: Gestion des serveurs PostgreSQL dans DevOps

Sur Debian 13, CAB MUST afficher un bloc par majeure PostgreSQL installable sur l’architecture locale, par ordre croissant, et identifier les versions en fin de support. Le bloc MUST présenter la source, le paquet APT, le binaire, la version complète, la licence et les chemins et tailles des clusters observables. Le lien APT MUST ouvrir le catalogue du moteur, la source MUST ouvrir l’Overview du dépôt et la licence MUST ouvrir la fiche PostgreSQL de CAB.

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
