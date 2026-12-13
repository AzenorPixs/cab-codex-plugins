## ADDED Requirements

### Requirement: Épinglage personnel des changes

CAB MUST permettre à un compte autorisé d’épingler une source OpenSpec depuis le catalogue de son projet. CAB MUST diffuser uniquement les épingles de ce compte dans le projet autorisé.

#### Scenario: Consulter et modifier les épingles

- **WHEN** le compte consulte Ouverts, Archivés ou Épinglés
- **THEN** CAB MUST afficher l’étoile et permettre l’épinglage ou le désépinglage
- **AND** Épinglés MUST réunir les changes ouverts et archivés épinglés par le compte, avec recherche et pagination.

#### Scenario: Conservation et isolation

- **WHEN** le compte recharge la page ou que son change rejoint une archive attestée
- **THEN** CAB MUST conserver l’épingle
- **AND** l’épingle MUST rester indépendante des autres comptes et des archives homonymes.

#### Scenario: Projet inaccessible

- **WHEN** un compte hors du périmètre demande les épingles d’un projet
- **THEN** CAB MUST refuser l’accès à leur lecture et à leur modification.
