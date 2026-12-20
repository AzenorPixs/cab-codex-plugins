## ADDED Requirements

### Requirement: Qualification de l’amendement TED dans l’atelier

Le moteur TED MUST employer le format de chemin privé déjà admis par
l’atelier pour le candidat d’un amendement de prévol. L’amendement MUST
conserver le confinement de l’atelier.

#### Scenario: Construire le candidat amendé dans l’atelier du RUN

- **GIVEN** un amendement TED Web admissible prépare un candidat isolé
- **WHEN** CAB qualifie ce candidat dans l’atelier du RUN
- **THEN** le chemin MUST suivre le même format de renouvellement que le candidat d’un prévol renouvelé
- **AND** CAB MUST continuer à refuser les autres chemins privés hors du format admis.
