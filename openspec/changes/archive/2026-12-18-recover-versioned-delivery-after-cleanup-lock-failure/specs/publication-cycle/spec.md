## ADDED Requirements

### Requirement: Reprise versionnée après interruption du verrou de nettoyage

CAB MUST borner le verrou du nettoyage de publication à la ligne de livraison. CAB MUST préserver le commit et les étapes acquises d’un reçu qui peut reprendre après une interruption de ce verrou.

#### Scenario: Relation facultative de la livraison sous PostgreSQL

- **WHEN** la lecture du nettoyage inclut une relation facultative
- **THEN** CAB MUST verrouiller uniquement la ligne de livraison et conserver le comportement du nettoyage pour les périmètres applicables.

#### Scenario: Reprise avant le premier effet distant

- **WHEN** le commit et le retrait local sont attestés et l’interruption au verrou est corrélée au reçu sans étape aval émise
- **THEN** CAB MUST vérifier les preuves locales, la configuration et les références distantes, puis reprendre les étapes restantes sur ce reçu sans recréer le commit ni le tag.
- **AND** CAB MUST rattacher les répétitions d’une même demande à la même admission.

#### Scenario: Preuves divergentes ou effet aval incertain

- **WHEN** une preuve de l’interruption, de la projection ou des références diverge, ou un effet aval ne peut pas être réconcilié
- **THEN** CAB MUST conserver le reçu protégé et expliquer la divergence.
