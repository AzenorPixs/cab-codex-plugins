## ADDED Requirements

### Requirement: Restitution d’un bail navigateur sur preuve du banc Docker

CAB MUST identifier chaque bail navigateur déclaré dans la recette Docker autorisée par le banc, le RUN, le passage, l’opération et son fencing. Il MUST restituer uniquement sur preuve de nettoyage et de vérification corrélée, ou sur un refus attesté avant effet.

#### Scenario: Effet incertain ou preuve divergente

- **WHEN** la recette expire, sa réponse est perdue ou le reçu diverge
- **THEN** CAB conserve les baux tant que le même effet ne peut pas être réconcilié
- **AND** la lecture du reçu durable ne redémarre pas la recette
