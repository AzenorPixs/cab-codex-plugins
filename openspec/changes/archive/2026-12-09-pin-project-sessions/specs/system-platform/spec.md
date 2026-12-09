## MODIFIED Requirements

### Requirement: Tableau global des sessions de projets
CAB MUST proposer Sessions dans le menu de /projects et exposer la page
/projects/sessions. Cette page MUST proposer les onglets Ouvertes, Archivées puis Épinglées
avec la présentation des onglets de la page Binaires. Ouvertes MUST être
l’onglet par défaut et reprendre le tableau des sessions par projet avec une
colonne Projets contenant son identifiant cliquable vers son accueil. Archivées
MUST afficher les archives des projets accessibles avec cette même colonne.

#### Scenario: Sessions de plusieurs projets
- **WHEN** le développeur ouvre /projects/sessions
- **THEN** les sessions non archivées des projets accessibles apparaissent dans le tableau
- **AND** la colonne Projets mène à l'accueil de chaque projet
- **AND** les liens RUN et actions restent rattachés au bon projet

#### Scenario: Affichage des sessions archivées
- **WHEN** le développeur sélectionne Archivées sur la page Sessions
- **THEN** les archives des projets accessibles apparaissent dans le tableau de la page Sessions
- **AND** le développeur peut revenir au tableau des sessions ouvertes en sélectionnant Ouvertes

### Requirement: Onglets des sessions d’un projet
La page /projects/{projectId}/sessions MUST proposer les onglets Ouvertes, Archivées puis Épinglées avec la même présentation que
la page globale des sessions. Chaque onglet MUST se limiter au projet sélectionné.

Les deux tableaux MUST présenter dans le même ordre RUN / Session, Change,
Profil, État, Étape, Tâches réalisées, Actualisations ou Archivage selon
l’onglet, Durée, Coût et Actions. Le tableau global MUST conserver sa colonne
Projets en tête. Une colonne étoile MUST précéder RUN / Session. Les actions restent propres à l’état de la session.

#### Scenario: Sessions d’un projet sélectionné
- **WHEN** le développeur ouvre la page Sessions d’un projet
- **THEN** Ouvertes est sélectionné et affiche les sessions ouvertes du projet
- **AND** Archivées affiche les sessions archivées de ce même projet

#### Scenario: Retour depuis un RUN remplacé
- **WHEN** le développeur clique sur le lien de retour aux archives dans le détail d’un RUN remplacé
- **THEN** CAB ouvre l’onglet Archivées de la page Sessions du projet correspondant

#### Scenario: Lire et actualiser les totaux d’un RUN
- **WHEN** le développeur consulte l’onglet Ouvertes ou Archivées
- **THEN** les trois dernières colonnes sont Durée, Coût et Actions
- **AND** la durée cumulée, son indicateur de complétude et le coût total correspondent à « Totale de tous les cycles » du Résumé du RUN
- **AND** la durée partielle et l’absence de mesure restent identifiables, et le coût est affiché avec quatre décimales
- **AND** CAB MUST persister ces valeurs par RUN dans la session de codage, reprendre l’historique à partir des mesures disponibles et fournir les valeurs dans Electric et dans la lecture initiale des archives
- **WHEN** CAB persiste une nouvelle mesure affectant les totaux
- **THEN** Electric actualise les cellules du RUN sans rechargement de la page

## ADDED Requirements

### Requirement: Épinglage personnel des sessions
CAB MUST permettre à un compte authentifié d’épingler ou de désépingler tout
RUN visible, ouvert ou archivé. L’état MUST être enregistré par compte dans
la table PostgreSQL runs et MUST être conservé lors de l’archivage du RUN.
Electric MUST diffuser à chaque compte uniquement ses épingles de projets
autorisés. Les demandes de modification MUST respecter cette même portée.

#### Scenario: Présentation et accessibilité de l’étoile
- **WHEN** un compte consulte Ouvertes, Archivées ou Épinglées
- **THEN** les tableaux MUST afficher une colonne resserrée avec une étoile jaune pour seul en-tête visible
- **AND** l’étoile de chaque ligne MUST être noire et blanche au repos et jaune comme l’en-tête quand la session est épinglée
- **AND** l’étoile de ligne MUST mesurer un pixel de moins que celle de l’en-tête et le bouton MUST exposer son nom et son état

#### Scenario: Épingler une session
- **WHEN** le compte active l’étoile d’une session ouverte ou archivée
- **THEN** les vues globale et projet affichent l’étoile jaune pour ce compte
- **AND** Electric actualise son état sans rechargement
- **AND** l’épingle reste visible après rechargement ou archivage du RUN

#### Scenario: Consulter les épingles
- **WHEN** le compte ouvre Épinglées
- **THEN** seules ses sessions épinglées autorisées et correspondant à la portée de la vue sont affichées, ouvertes et archivées ensemble
- **AND** la recherche et la pagination portent sur cette sélection
- **WHEN** le compte désépingle une session
- **THEN** elle disparaît de cet onglet
- **AND** l’état des épingles des autres comptes reste inchangé
