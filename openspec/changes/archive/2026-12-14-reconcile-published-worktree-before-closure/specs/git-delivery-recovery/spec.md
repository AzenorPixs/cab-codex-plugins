## MODIFIED Requirements

### Requirement: Restitution sûre du worktree d’un change

CAB MUST conserver le worktree privé et ses références tant qu’un travail à reprendre, une publication, une réconciliation ou un effet indéterminé subsiste. CAB MUST vérifier l’identité du worktree et la couverture de sa restitution avant de le retirer.

#### Scenario: Atelier de test nettoyé avant publication
- **WHEN** le passage Nettoyage retire l’atelier de test sous /tmp
- **THEN** le worktree du change reste disponible pour la réconciliation et la publication

#### Scenario: Clôture et restitution
- **WHEN** les résultats et la restitution sont prouvés pour le seul worktree concerné
- **THEN** CAB clôture et retire le worktree selon le profil applicable, avec un reçu et sans modifier les copies des autres changes

#### Scenario: Sources du RUN concordantes avant la Clôture

- **WHEN** la Publication d’un RUN GIT ou CICD est confirmée
- **THEN** CAB MUST vérifier avant la Clôture la concordance des chemins source attribués au RUN entre le commit attesté, l’index commun et la copie principale
- **AND** CAB MUST maintenir la reprise ouverte tant qu’un chemin source du RUN attend sa réconciliation
- **AND** les états des fichiers extra-RUN et les rapports produits par CAB à la Clôture MUST rester préservés

#### Scenario: Report en attente après confirmation des forges

- **WHEN** une livraison confirmée possède un report incomplet ou dont la preuve doit être actualisée
- **THEN** CAB MUST exposer les préimages, les chemins concernés et le parcours de reprise sur le même reçu
- **AND** CAB MUST reprendre le seul report admissible, sans rejouer le commit, la publication ou la construction des artefacts
