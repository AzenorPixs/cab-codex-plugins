## ADDED Requirements

### Requirement: Couverture intégrale avant retrait d’une archive reprise

Une archive partiellement reprise MUST rester en place. Le suivi des tâches
de cette archive MUST indiquer les reprises prouvées et les tâches restantes.

#### Scenario: Lot mixte

- **WHEN** une archive est entièrement reprise et qu’une autre contient une tâche sans reprise qualifiée
- **THEN** CAB MUST permettre le retrait de la première sur preuves et conserver la seconde et ses contributions SGS.

#### Scenario: Reprise d’une tâche d’origine ouverte

- **WHEN** une tâche d’origine ouverte est déclarée reprise
- **THEN** CAB MUST exiger une preuve de qualification de la tâche de destination.
