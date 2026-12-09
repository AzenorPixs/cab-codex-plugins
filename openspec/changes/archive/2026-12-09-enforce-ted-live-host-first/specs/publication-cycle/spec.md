## MODIFIED Requirements

### Requirement: Report des modifications TED revues

Le report vers les sources d'un RUN TED qualifié SHALL dépendre de la réussite des essais sur le consommateur actif de l’hôte attesté dans le reçu et de l'acceptation de la revue portant sur le même état du déploiement. CAB SHALL vérifier que les sources reçoivent le diff revu sans dérive concurrente. Le report intervient avant la publication si elle fait partie du RUN.

#### Scenario: Report après revue

- **WHEN** les essais hôte et la revue acceptent le même état et que les bases sont toujours conformes
- **THEN** toutes les modifications source du périmètre TED validé sont reportées

#### Scenario: Refus du report sans preuve du consommateur actif

- **WHEN** la qualification provient seulement d’une copie privée ou d’un atelier
- **THEN** CAB MUST conserver la preuve de cette qualification et refuser le report TED actif et la publication qui en dépend
