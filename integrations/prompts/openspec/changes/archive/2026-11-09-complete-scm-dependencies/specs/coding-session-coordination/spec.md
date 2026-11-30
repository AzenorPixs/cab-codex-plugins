## MODIFIED Requirements

### Requirement: Décision explicite lors d'un blocage

Les sessions SCM et SCMP MUST traiter les dépendances nécessaires à leur mandat
dans le périmètre autorisé et MUST proposer au développeur toute extension ou
spécification nécessaire hors périmètre, avant de poursuivre après validation.
Les sessions CISM, CISMP, ISM et ISMP MUST demander le choix explicite entre
pause et arrêt lorsque leurs unités indépendantes autorisées sont épuisées.
Les changes incomplets MUST rester ouverts et leurs preuves MUST être préservées.

#### Scenario: Dépendance traitable dans SCM

- **WHEN** une dépendance nécessaire relève du périmètre autorisé de SCM ou SCMP
- **THEN** la session la réalise et la valide avant de poursuivre son mandat.

#### Scenario: Extension nécessaire dans SCM

- **WHEN** une dépendance nécessite une extension ou un change OpenSpec supplémentaire
- **THEN** la session propose le périmètre et les spécifications au développeur
- **AND** elle attend sa validation explicite avant les écritures correspondantes.

#### Scenario: Pause validée

- **WHEN** le développeur choisit la pause d'une session CISM, CISMP, ISM ou ISMP bloquée
- **THEN** cette session applique une pause sûre selon son protocole sans clôturer son RUN.

#### Scenario: Arrêt validé

- **WHEN** le développeur choisit l'arrêt d'une session CISM, CISMP, ISM ou ISMP bloquée
- **THEN** cette session enregistre le blocage et désarme son RUN lorsqu'il existe.

#### Scenario: Décision absente

- **WHEN** aucune décision explicite n'a été reçue pour une session CISM, CISMP, ISM ou ISMP bloquée
- **THEN** la session ne choisit ni la pause ni l'arrêt à la place du développeur.

#### Scenario: Dépendance impossible ou autorisation refusée

- **WHEN** une dépendance ne peut être traitée ou son autorisation est refusée
- **THEN** la session rapporte l'obstacle et préserve les preuves sans déclarer le mandat terminé.
