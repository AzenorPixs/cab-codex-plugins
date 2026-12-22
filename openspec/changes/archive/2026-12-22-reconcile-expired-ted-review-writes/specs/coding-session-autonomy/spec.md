## ADDED Requirements

### Requirement: Reprise des écritures expirées d’une revue TED reportée

CAB MUST admettre la preuve de fusion d’un worktree privé lors d’une revue TED dont le report reste attesté. Le contrôle des écritures expirées et de l’avance commune MUST conserver les protections de fusion, de concurrence et d’effets indéterminés.

#### Scenario: Avance Git après report TED

- **GIVEN** une revue TED attestée sans publication engagée
- **WHEN** la branche avance sur un chemin dont la réservation a expiré
- **THEN** CAB MUST pouvoir prouver et rapprocher les écritures du même RUN avant une nouvelle qualification.

#### Scenario: Reçu manquant

- **WHEN** l’état du report ou son empreinte ne correspond pas au reçu
- **THEN** CAB MUST garder la reprise protégée.
