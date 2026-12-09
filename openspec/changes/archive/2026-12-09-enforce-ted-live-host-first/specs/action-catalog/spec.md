## MODIFIED Requirements

### Requirement: Mandat TED composable

CAB SHALL distribuer TED comme mandat de RUN. Son admission SHALL dépendre de ses propres prérequis, indépendamment des autres actions sélectionnées.

#### Scenario: Composition du RUN

- **WHEN** le développeur sélectionne TED avec des actions du RUN compatibles avec son cadrage
- **THEN** CAB conserve la révision du mandat TED et applique ses règles au RUN

#### Scenario: Contrat TED des nouveaux RUN

- **WHEN** un nouveau RUN sélectionne TED
- **THEN** l’admission MUST suivre le contrat du déploiement actif et de son report conditionnel
- **AND** les RUN déjà admis MUST conserver leur profil et leurs reçus
