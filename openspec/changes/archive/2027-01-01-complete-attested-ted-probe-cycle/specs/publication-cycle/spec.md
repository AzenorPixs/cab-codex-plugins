## ADDED Requirements

### Requirement: Projection du cycle d’une sonde complétée sur preuves

CAB SHALL comptabiliser les étapes couvertes par un reçu de complétion administratif de sonde TED en distinguant les étapes attestées et les dispenses du profil.

#### Scenario: Cycle dûment complété

- **GIVEN** un reçu de complétion conservé dans le journal du même RUN
- **WHEN** CAB projette ou reconstruit sa progression
- **THEN** la progression indique le cycle complet et distingue la preuve du prévol, la vérification administrative, la clôture et les dispenses justifiées
- **AND** ces dispositions ne fabriquent ni tentative, ni temps d’exécution, ni validation d’une livraison
