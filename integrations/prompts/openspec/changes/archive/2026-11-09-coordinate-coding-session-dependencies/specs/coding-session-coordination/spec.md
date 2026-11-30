## ADDED Requirements

### Requirement: Décision explicite lors d'un blocage

Quand les unités indépendantes autorisées sont épuisées et qu'une dépendance
empêche de continuer, la session MUST demander au développeur de choisir une
pause ou un arrêt avec désarmement du RUN lorsqu'il existe. Le change incomplet MUST rester
ouvert et les preuves MUST être préservées.

#### Scenario: Pause validée

- **WHEN** le développeur choisit la pause
- **THEN** la session applique la pause sûre du contrat CAB et conserve les
  éléments nécessaires à une reprise et à la consultation des avis.

#### Scenario: Arrêt validé

- **WHEN** le développeur choisit l'arrêt
- **THEN** la session enregistre le blocage, réconcilie ses effets et désarme
  son RUN lorsqu'il existe selon le contrat applicable, sans perturber les autres sessions.

#### Scenario: Décision absente

- **WHEN** aucune décision explicite n'a été reçue
- **THEN** la session ne choisit ni la pause ni l'arrêt à la place du développeur.
