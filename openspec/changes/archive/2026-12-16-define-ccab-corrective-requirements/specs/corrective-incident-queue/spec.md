## ADDED Requirements

### Requirement: Correctifs CCAB agnostiques

Chaque correctif CCAB SHALL rétablir le comportement dans le mécanisme commun à tous les projets, changes et RUN concernés. Sa qualification SHALL couvrir le scénario signalé et au moins un autre contexte pertinent. Les identifiants, chemins, versions et particularités du RUN déclarant SHALL rester des données de qualification.

#### Scenario: Même défaut dans deux contextes

- **WHEN** un incident est reproduit sur le RUN déclarant puis dans un autre contexte pertinent
- **THEN** le même mécanisme corrigé satisfait le comportement attendu dans les deux contextes.

### Requirement: Correctifs CCAB résilients

Chaque correctif CCAB SHALL préserver l'état attesté, les reçus et leur provenance lors d'une interruption ou d'un échec partiel. Une reprise SHALL continuer depuis le dernier état prouvé. Un effet `UNKNOWN` SHALL conserver son reçu et ses protections jusqu'à sa réconciliation sur preuves et SHALL NOT être rejoué.

#### Scenario: Interruption après un effet partiel

- **WHEN** une opération reprend après une interruption alors qu'un effet est attesté et qu'un autre est `UNKNOWN`
- **THEN** CAB conserve les reçus initiaux, préserve l'effet attesté et réconcilie l'effet incertain avant toute reprise qui en dépend.

### Requirement: Correctifs CCAB idempotents

Pour les opérations à effet concernées par le correctif, une demande répétée avec le même identifiant stable et la même intention SHALL retrouver l'opération existante et son reçu, y compris si la réponse a été perdue ou si plusieurs appels arrivent simultanément. Le même identifiant pour une intention différente SHALL être refusé avec un motif explicite. Les répétitions SHALL NOT dupliquer les effets.

#### Scenario: Réponse perdue et appels concurrents

- **WHEN** une réponse est perdue et que la même demande est renouvelée, y compris en concurrence
- **THEN** CAB retourne le suivi de la même opération et de son reçu et un seul effet est exécuté.

#### Scenario: Identifiant réutilisé avec une intention différente

- **WHEN** une demande réutilise un identifiant existant avec une intention différente
- **THEN** CAB refuse la demande avec le motif de divergence et préserve le reçu initial.

### Requirement: Correctifs CCAB autonomes pour CAB et le LLM

CAB SHALL effectuer les vérifications, transitions et reprises déterministes autorisées et exposer l'état observé, son motif, les preuves et les actions admissibles. Le LLM SHALL poursuivre le traitement dans le mandat acquis jusqu'au résultat vérifié ou à un blocage précis. Une sollicitation du développeur SHALL correspondre à une décision nécessaire ou à un acte hors mandat.

#### Scenario: Reprise déterministe autorisée

- **WHEN** les preuves et le mandat rendent une reprise admissible
- **THEN** CAB expose le résultat ou l'action autorisée et le LLM poursuit le traitement sans demander une nouvelle confirmation générique.

### Requirement: Correctifs CCAB permissifs

Chaque correctif CCAB SHALL accepter les variantes conformes, y compris les états historiques compatibles, et permettre les actions indépendantes dont les préconditions sont satisfaites. CAB SHALL identifier la condition qui suspend une action et SHALL appliquer ses contrôles d'identité, de droits, de concurrence et d'effets incertains à l'action concernée.

#### Scenario: État historique compatible et action dépendante suspendue

- **WHEN** un état historique satisfait le contrat et qu'une autre action attend une preuve
- **THEN** le traitement compatible et les actions indépendantes admissibles progressent, et CAB indique la preuve attendue pour l'action suspendue.
