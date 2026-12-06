## ADDED Requirements

### Requirement: Actualisation de l’état des incidents par Electric

CAB MUST actualiser la page courante du tableau des incidents lorsqu’Electric signale un changement de la liste des états. Le flux MUST limiter les données à l’identifiant de l’incident, à son projet et à son état. Le serveur MUST filtrer sur le projet autorisé avant de transmettre la requête.

#### Scenario: Résolution dans une autre session

- **WHEN** un incident du projet affiché passe à l’état résolu
- **THEN** le tableau relit sa page sans attendre l’intervalle de rafraîchissement périodique et conserve ses filtres.

#### Scenario: Transport indisponible ou projet non autorisé

- **WHEN** le transport Electric est indisponible
- **THEN** le tableau conserve son rafraîchissement HTTP périodique
- **AND** un demandeur sans accès au projet ne reçoit aucune donnée pour ce projet.
