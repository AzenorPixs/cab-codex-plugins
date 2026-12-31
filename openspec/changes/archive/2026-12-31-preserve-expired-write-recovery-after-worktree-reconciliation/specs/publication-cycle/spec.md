## MODIFIED Requirements

### Requirement: Reprise des écritures expirées avec fusion prouvée du worktree

Avant qualification, CAB MUST pouvoir reprendre la réservation des écritures expirées d’un worktree privé lorsque la branche commune a avancé et que la fusion du contenu écrit est vérifiée.

#### Scenario: Avance compatible sur un chemin commun

- **WHEN** la préimage privée, l’index et les preuves de réservation correspondent et que la branche commune contient une contribution compatible sur le même chemin
- **THEN** CAB MUST lier l’aperçu de fusion au reçu de reprise et revérifier sa concordance avant de réacquérir les réservations du même RUN.
- **AND** CAB MUST conserver les sources et l’index lors de l’aperçu et utiliser le passage normal de qualification pour intégrer et tester le résultat.

#### Scenario: Divergence ou effet non réconcilié

- **WHEN** le contenu, le mode, la branche, l’index, une réservation étrangère ou un effet non réconcilié empêche de prouver cette fusion
- **THEN** CAB MUST garder la reprise protégée et conserver les preuves antérieures.

#### Scenario: Consommer la preuve d’une réconciliation déjà effectuée

- **WHEN** la réconciliation générale du worktree privé est déjà attestée après l’expiration des baux d’écriture du même RUN en attente
- **THEN** CAB MUST lier la reprise au reçu exact de l’avance, conserver les observations historiques et proposer une nouvelle tentative sur le même RUN
- **AND** CAB MUST vérifier que les chemins expirés, leur index partagé et l’identité du worktree concordent avant d’admettre les écritures
- **AND** CAB MUST refuser une avance non attestée, un chemin modifié ou un effet non réconcilié sans refaire la réconciliation.

#### Scenario: Réconciliation générale demandée pendant une reprise de bail

- **WHEN** le worktree doit avancer alors qu’une reprise spécialisée est requise pour des écritures expirées
- **THEN** CAB MUST refuser le parcours général avant de déplacer le worktree ou de modifier son index.
