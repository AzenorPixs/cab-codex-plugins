## MODIFIED Requirements

### Requirement: Étapes et tâches du tableau des sessions

Le tableau MUST afficher étape et tâches réalisées. Les nouveaux RUN MUST
employer douze étapes dans cet ordre : Initialisation, Prévol, Analyse, Cadrage,
Spécification, Lecture du skill Version, Implémentation, Vérifications, Revue,
Archivage, Statistiques et Clôture. Les RUN historiques MUST conserver le sens
de leurs onze étapes. Le propriétaire MUST pouvoir reculer. Une étape absente
MUST rester non renseignée. Les compteurs MUST venir du tasks.md canonique.

#### Scenario: Position et avancement distincts
- **WHEN** la position déclarée ou les cases du tasks.md changent
- **THEN** la projection reflète ces données et elles ne valident ni l’accusé du skill ni le gate terminal.

#### Scenario: Avancements simultanés dans des worktrees distincts
- **WHEN** deux RUN observent des états différents de tasks.md dans leurs racines d’écriture
- **THEN** CAB MUST projeter le compteur de chacun dans sa propre ligne et diffuser ses changements sans rechargement.

### Requirement: Détail du RUN lié au change

Un clic sur le RUN MUST ouvrir /projects/<project_id>/runs/<run_id>. La page MUST
afficher identité, état, change, SID, étape, phase, activité observée, mandat, gate,
demandes indécises, jalon prouvé, attente, blocages et les étapes du cycle propre
au RUN. Elle MUST montrer les tâches du change et leur provenance. Une donnée
absente MUST rester Non observé ou Non renseigné.

#### Scenario: Change archivé ou indisponible
- **WHEN** la page du RUN est consultée
- **THEN** les tâches proviennent du change unique actif ou archivé ou sont signalées indisponibles sans lecture hors projet.

#### Scenario: Tâche modifiée pendant la consultation
- **WHEN** le libellé, l’ordre ou l’état d’une tâche du RUN change dans la racine vérifiée
- **THEN** CAB MUST diffuser la modification au détail du RUN ouvert, y compris si le compteur reste identique.

### Requirement: Tâches mémorisées par change
La table change_tasks MUST conserver chaque tâche avec son change, identité de
source, libellé, état, ordre, ligne, empreinte et date d’observation. tasks.md MUST
rester la source de vérité. Une tâche retirée du fichier MUST être conservée comme
inactive ; un fichier indisponible MUST NOT effacer les observations antérieures.

#### Scenario: Cases modifiées et tâche retirée
- **WHEN** tasks.md est actualisé puis observé
- **THEN** les tâches et compteurs sont actualisés atomiquement, les tâches retirées restent mémorisées et aucun gate du RUN n’est validé par les cases

#### Scenario: Provenance isolée et indisponibilité
- **WHEN** le RUN possède un worktree
- **THEN** CAB MUST observer ses tâches indépendamment du change canonique partagé
- **AND** CAB MUST conserver la dernière observation avec son état si la source est momentanément indisponible.
