## ADDED Requirements

### Requirement: Candidat TED couvrant l’ensemble du projet

Le profil TED `project-worktree` MUST qualifier le worktree privé préparé par CAB pour le RUN sur l’hôte du codeur. Le candidat MUST fournir toute l’arborescence projet admissible aux essais en lecture seule. Les écritures MUST suivre les réservations CAB et les autorisations du RUN, indépendamment du type de fichier et de sa présence dans une publication.

#### Scenario: Modifier des intégrations et d’autres sources sur l’hôte

- **WHEN** le worktree du RUN est vérifié et des chemins du projet sont cadrés
- **THEN** les commandes, skills, références, plugins, manifestes et autres sources sont accessibles dans le candidat
- **AND** les opérations d’écriture utilisent les chemins réservés, y compris les ajouts et suppressions autorisés

#### Scenario: Protéger les chemins du candidat

- **WHEN** le worktree est absent, substitué ou comporte une modification visible hors cadrage
- **THEN** CAB refuse la qualification de cet état et ne l’atteste pas pour le report

### Requirement: Preuves du candidat TED complet

CAB MUST rattacher les essais, la revue et le report TED à la même révision du worktree. Il MUST vérifier les empreintes des écritures avant d’attester le report. Une revue refusée MUST préserver le candidat isolé pour correction. La qualification MUST être réexaminée après toute variation qui affecte la preuve nécessaire à la publication.

#### Scenario: Revoir et reporter les fichiers validés

- **WHEN** les essais réussissent sur la révision du candidat et que les écritures cadrées sont constatées
- **THEN** CAB atteste le report dans le worktree d’écriture du RUN, qui fournit ensuite les sources au parcours Git

#### Scenario: Refuser un résultat périmé

- **WHEN** le candidat diverge après les essais ou la revue
- **THEN** CAB refuse d’utiliser la preuve antérieure pour le report ou la publication et demande une preuve sur la révision courante

#### Scenario: Reprendre une correction après un refus

- **WHEN** la revue refuse le candidat
- **THEN** le worktree reste isolé et les sources communes restent protégées
- **AND** l’autorité du RUN peut reprendre la qualification après correction et contrôle de la révision
