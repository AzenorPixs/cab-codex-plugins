## ADDED Requirements

### Requirement: Réconciliation d’un bail expiré après avance Git

CAB MUST proposer une reprise du même RUN sur un aperçu liant le constat du
bail, le RUN, les chemins, la branche et les index aux preuves courantes. CAB
MUST contrôler ces preuves sous verrou à l’application puis à l’ouverture du
passage indiqué, conserver les reçus et refuser les effets non résolus.

#### Scenario: Avance compatible

- **WHEN** la référence courante descend de la référence observée et toutes les écritures concernées restent prouvées et compatibles
- **THEN** CAB MUST autoriser une nouvelle tentative au passage proposé du même RUN.

#### Scenario: Divergence

- **WHEN** un aperçu a changé, un chemin est réservé par un tiers, un effet est indéterminé ou une écriture recouvre une modification incompatible
- **THEN** CAB MUST refuser l’application ou la transition et préserver les preuves.
