## ADDED Requirements

### Requirement: Reprise de qualification après rétablissement de l’accès au worktree

CAB MUST permettre la reprise du même RUN avant publication lorsque la réconciliation de son worktree a empêché la lecture d’une source par l’atelier et que l’accès est rétabli. CAB MUST lier la reprise aux reçus, à la révision actuelle, à l’identité du worktree et au passage d’origine.

#### Scenario: Reprendre une qualification en échec ou clôturée bloquée

- **WHEN** les reçus d’un passage de Vérifications prouvent un refus de lecture attribuable à l’avance du worktree
- **AND** la source, la révision et les accès sont vérifiés et aucun effet incertain ou concurrent n’empêche la reprise
- **THEN** CAB conserve les reçus de qualification et de blocage et ouvre une nouvelle tentative de Vérifications sur le même RUN
- **AND** la même demande retrouve son reçu sans créer de seconde tentative

#### Scenario: Protéger un RUN à la frontière de publication

- **WHEN** le worktree ou les reçus divergent, un accès reste indisponible ou un effet demeure indécis
- **THEN** CAB refuse la reprise et expose la condition empêchante
