## ADDED Requirements

### Requirement: Recette de navigateurs dans un conteneur Docker dédié

CAB MUST réserver atomiquement le banc Docker et les navigateurs de sa recette. CAB MUST vérifier séparément que le conteneur isolé et les ressources créées pour la tentative ont disparu avant de rendre leurs baux.

#### Scenario: Restituer Chromium et Firefox après la recette

- **WHEN** le conteneur de la recette est nettoyé et son absence vérifiée
- **THEN** seuls les baux de navigateurs corrélés à cette opération peuvent être restitués
- **AND** les ressources étrangères et les reçus de la tentative restent préservés
