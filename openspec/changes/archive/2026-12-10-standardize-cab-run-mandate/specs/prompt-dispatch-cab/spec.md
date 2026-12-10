## ADDED Requirements

### Requirement: Parcours d’exécution des prompts distribués

Le corpus distribué MUST déclarer les parcours utilisables pour chaque prompt
et le résolveur MUST les restituer. Le parcours dans le chat MUST préserver
les diagnostics et consultations sans RUN. Un prompt MAY analyser dans le chat
avant une ouverture autorisée, ou contribuer à un RUN auquel il est rattaché.
Une entrée locale sans déclaration MUST conserver son parcours historique.
Toute ouverture effective reste soumise au mandat de base défini dans le
catalogue Actions.

#### Scenario: Diagnostic en lecture seule

- **WHEN** le développeur invoque RDB
- **THEN** le résolveur indique le parcours dans le chat et aucune ouverture de RUN n’a lieu

#### Scenario: Préparer une transition vers un RUN

- **WHEN** le développeur invoque une procédure qui prévoit une analyse puis une ouverture
- **THEN** le résolveur restitue ces parcours et la procédure conserve les validations avant ouverture
