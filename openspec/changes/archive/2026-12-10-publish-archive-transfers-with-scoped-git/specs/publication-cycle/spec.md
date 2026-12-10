## ADDED Requirements

### Requirement: Publication GIT d’un retrait préparé dans le worktree

Sous GIT, CAB MUST retirer les archives intégralement couvertes et approuvées
du worktree du RUN au Nettoyage. La publication du même RUN MUST inclure
les suppressions exactes attestées, sans intégrer d’index étranger.

#### Scenario: Effet dans le worktree puis vérification des forges

- **WHEN** la couverture intégrale et l’aperçu restent valides
- **THEN** CAB MUST enregistrer le retrait isolé avant la publication
- **AND** CAB MUST réconcilier la copie principale après vérification de la publication.
