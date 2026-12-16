## ADDED Requirements

### Requirement: Publication avec retrait différé sur preuve locale

Après commit attesté, CAB MUST pouvoir différer le retrait d’un worktree retenu à cause d’un contenu local connu si le report du commit est observé sans divergence. CAB MUST poursuivre les seuls envois admissibles sur le même reçu et conserver la copie. CAB MUST conserver la protection si le report, les références ou un effet de retrait restent indéterminés.

#### Scenario: Contenu local conservé
- **WHEN** le commit est vérifié et le retrait est refusé pour contenu local
- **THEN** CAB atteste la conservation de la copie et poursuit les envois sur ce commit

#### Scenario: Projection ou retrait indéterminé
- **WHEN** la projection diverge ou le retrait reste indéterminé
- **THEN** CAB empêche la continuation qui dépend de cette preuve
