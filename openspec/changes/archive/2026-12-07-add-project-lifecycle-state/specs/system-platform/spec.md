## ADDED Requirements

### Requirement: État public du projet

CAB MUST lire `PROJECT_STATE` dans le fichier `project.env` du projet avec
le parseur littéral et la liste fermée de codes du parcours. PostgreSQL MUST
conserver le code anglais dans `projects.project_state`. La projection
Electric du projet MUST refléter la même valeur et rester limitée aux projets
autorisés.

#### Scenario: Déclaration valide

- **GIVEN** un projet dont le fichier déclare `PROJECT_STATE=changes_declared`
- **WHEN** CAB synchronise les métadonnées du projet
- **THEN** la colonne PostgreSQL et la projection Electric portent `changes_declared`.

#### Scenario: Valeur absente ou invalide

- **WHEN** la déclaration est absente, invalide ou ambiguë
- **THEN** la projection MUST signaler l’absence d’état déterminé et MUST NOT exposer une valeur non admise.

### Requirement: Affichage de l’état du projet

Le bloc Projet MUST afficher la ligne « État » juste après « Version » avec
le libellé français court de l’état ou « À déterminer ». La valeur MUST
ouvrir un Overview en lecture seule avec les codes anglais à gauche, leur
description française alignée à droite et la ligne courante en gras et
surlignée. Les mises à jour Electric MUST actualiser la valeur et la ligne
courante même lorsque l’Overview est ouvert.

#### Scenario: Affichage et actualisation

- **GIVEN** un projet à l’état `specification_complete`
- **WHEN** l’utilisateur ouvre l’Overview et que la projection passe à `changes_declared`
- **THEN** le bloc affiche « Changes déclarés » et la ligne `changes_declared` porte la mise en évidence.
