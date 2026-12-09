## MODIFIED Requirements

### Requirement: Reprise d’une écriture après expiration du bail

CAB MUST renouveler le bail d’une écriture vérifiée et consigner l’état du fichier à l’expiration. Le propriétaire MUST pouvoir reprendre la même étape du même RUN avec un lot de chemins ajustable. CAB MUST acquérir le nouveau lot ensemble et vérifier les écritures à partir de nouvelles empreintes. Les autorisations, la frontière Git et les protections des effets incertains MUST être préservées.

#### Scenario: Écriture interrompue en Implémentation

- **WHEN** la réservation expire avant le constat de fin d’écriture
- **THEN** CAB conserve un état de reprise et l’empreinte observée
- **AND** le propriétaire reprend la même étape, le même RUN et le même index à l’aide de nouvelles réservations

#### Scenario: Modification concurrente

- **WHEN** l’index ou la branche a changé depuis le constat d’expiration, ou un autre RUN détient un chemin demandé
- **THEN** CAB refuse la reprise avec un diagnostic précis et préserve les fichiers

#### Scenario: Effet incertain à l’expiration

- **WHEN** CAB ne peut pas exclure un effet non résolu
- **THEN** CAB préserve la réservation protégée et attend la réconciliation

#### Scenario: Empreinte de fichier modifiée après restitution

- **WHEN** un fichier demandé a changé depuis le constat d’expiration et que la frontière Git est restée identique
- **THEN** CAB repart de l’état observé lors de la nouvelle acquisition
- **AND** CAB exige une nouvelle preuve d’écriture de la tentative

#### Scenario: Lot de fichiers révisé pendant l’étape

- **WHEN** le propriétaire redemande une partie des chemins précédents, en ajoute ou les remplace
- **THEN** CAB vérifie les autorisations et les conflits des chemins demandés
- **AND** CAB laisse les fichiers retirés en l’état sans valider leurs écritures expirées
