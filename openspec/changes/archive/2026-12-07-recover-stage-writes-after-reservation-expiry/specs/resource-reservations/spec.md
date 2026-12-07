## ADDED Requirements

### Requirement: Reprise d’une écriture après expiration du bail

CAB MUST renouveler un bail utilisé par une écriture dont l’exécution est vérifiée. À l’expiration, CAB MUST enregistrer l’état de chaque fichier avant restitution. Une expiration MUST rendre l’étape reprenable dans le même RUN. CAB MUST réacquérir les chemins, comparer leurs empreintes et vérifier les limites de l’index avant la reprise. Un effet incertain ou une divergence MUST préserver les protections.

#### Scenario: Écriture interrompue en Implémentation

- **WHEN** la réservation expire avant le constat de fin d’écriture
- **THEN** CAB conserve un état de reprise et l’empreinte observée
- **AND** le propriétaire reprend la même étape, le même RUN et le même index à l’aide de nouvelles réservations

#### Scenario: Modification concurrente

- **WHEN** une empreinte observée à la restitution a changé ou un autre RUN détient le chemin
- **THEN** CAB refuse la reprise du chemin avec un diagnostic précis et préserve les fichiers

#### Scenario: Effet incertain à l’expiration

- **WHEN** CAB ne peut pas exclure un effet non résolu
- **THEN** CAB préserve la réservation protégée et attend la réconciliation
