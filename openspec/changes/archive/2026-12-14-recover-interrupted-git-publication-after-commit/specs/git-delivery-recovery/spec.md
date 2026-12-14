## ADDED Requirements

### Requirement: Périmètre de la projection Git après commit

La projection du worktree MUST utiliser le filtre commun des rapports de statistiques et préserver les écritures hors périmètre de la livraison.

#### Scenario: Projection d’un commit qualifié avec des rapports préexistants

- **WHEN** CAB inspecte la projection du commit attesté avant les envois
- **THEN** il MUST distinguer la projection qualifiée des rapports et des écritures étrangères au change.
