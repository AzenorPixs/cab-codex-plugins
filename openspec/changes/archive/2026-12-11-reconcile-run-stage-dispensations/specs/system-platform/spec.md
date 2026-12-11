## ADDED Requirements

### Requirement: Recalcul des dispenses historiques

CAB MUST recalculer les projections historiques des RUN à partir des dispenses finales attestées et des dispenses explicites de leur profil. CAB MUST conserver les états, reçus de clôture et épingles personnelles. La lecture initiale et Electric MUST exposer la projection recalculée.

#### Scenario: Deux profils dans le même projet

- **WHEN** CAB recalcule un RUN ayant validé une dispense finale de Publication et un RUN de revalidation dont les cinq étapes requises sont validées
- **THEN** chaque projection reflète ses propres dispenses, avec un seul crédit par étape et sans ouverture de nouveau RUN.
