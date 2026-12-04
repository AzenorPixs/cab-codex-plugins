## ADDED Requirements

### Requirement: Report des modifications TED revues

Le report vers les sources d'un RUN TED qualifié SHALL dépendre de la réussite des essais directement sur l'hôte et de l'acceptation de la revue portant sur le même état du déploiement. CAB SHALL vérifier que les sources reçoivent le diff revu sans dérive concurrente. Le report intervient avant la publication si elle fait partie du RUN.

#### Scenario: Report après revue

- **WHEN** les essais hôte et la revue acceptent le même état et que les bases sont toujours conformes
- **THEN** toutes les modifications source du périmètre TED validé sont reportées
