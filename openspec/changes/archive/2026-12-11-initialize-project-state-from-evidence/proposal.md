## Pourquoi

Le recalcul CAB peut faire progresser un jalon déclaré. Un projet dont la
clé est absente attend encore une proposition du LLM, même si les preuves
corroborent un seul état.

## Périmètre

- Évaluer les projets READY à leur déclaration et lors de la réconciliation.
- Initialiser sur preuve unique avec l’écriture conditionnelle existante.
- Exposer le motif d’attente et conserver le parcours de proposition motivée.
- Couvrir les courses, la protection des déclarations et l’idempotence.

## Capacité modifiée

- `protocol-continuity` — Détermination conjointe de l’état initial.
