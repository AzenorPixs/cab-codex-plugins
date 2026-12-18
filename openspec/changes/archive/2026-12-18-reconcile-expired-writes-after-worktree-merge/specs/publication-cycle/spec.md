## ADDED Requirements

### Requirement: Reprise des écritures expirées avec fusion prouvée du worktree

Avant qualification, CAB MUST pouvoir reprendre la réservation des écritures expirées d’un worktree privé lorsque la branche commune a avancé et que la fusion du contenu écrit est vérifiée.

#### Scenario: Avance compatible sur un chemin commun

- **WHEN** la préimage privée, l’index et les preuves de réservation correspondent et que la branche commune contient une contribution compatible sur le même chemin
- **THEN** CAB MUST lier l’aperçu de fusion au reçu de reprise et revérifier sa concordance avant de réacquérir les réservations du même RUN.
- **AND** CAB MUST conserver les sources et l’index lors de l’aperçu et utiliser le passage normal de qualification pour intégrer et tester le résultat.

#### Scenario: Divergence ou effet non réconcilié

- **WHEN** le contenu, le mode, la branche, l’index, une réservation étrangère ou un effet non réconcilié empêche de prouver cette fusion
- **THEN** CAB MUST garder la reprise protégée et conserver les preuves antérieures.
