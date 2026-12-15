## MODIFIED Requirements

### Requirement: Rapprochement propre de la base avant prévol

CAB MUST permettre l’avance de la base du worktree d’un RUN direct dès le
prévol lorsque la cible descend de la base, que l’arbre de travail et son
index sont propres, que l’index de session est absent ou admissible et
qu’aucun effet protégé n’est en cours. L’aperçu MUST identifier le worktree,
la branche privée, la base et la tête cible sans modifier le worktree.

#### Scenario: Avance autorisée sur aperçu vérifié

- **WHEN** l’autorité du RUN approuve l’aperçu courant d’une avance sans conflit
- **THEN** CAB MUST actualiser la branche privée et la base du même RUN, puis enregistrer le reçu
- **AND** un prévol TED refusé reste réexécutable selon ses gardes existantes

#### Scenario: Nouvelle modification ou cible divergente

- **WHEN** la tête, l’arbre ou l’index diverge de l’aperçu, ou que la cible ne descend plus de la base
- **THEN** CAB MUST refuser l’avance sans appliquer de résolution implicite
- **AND** le parcours de rapprochement avec conflits reste disponible pour les modifications admissibles

#### Scenario: Avance avec fichiers locaux admissibles

- **GIVEN** la branche cible descend de la base du RUN et des fichiers locaux existent dans son worktree
- **WHEN** la comparaison à trois voies sans conflit est approuvée avec son empreinte
- **THEN** CAB MUST appliquer le rapprochement vérifié, conserver les fichiers locaux et enregistrer l’avance sur le même RUN
- **AND** CAB MUST refuser l’application si l’aperçu devient obsolète.
