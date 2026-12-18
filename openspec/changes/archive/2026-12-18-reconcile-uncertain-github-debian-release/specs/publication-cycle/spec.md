## ADDED Requirements

### Requirement: Reprise d’une release Debian GitHub incertaine sur preuve d’absence

CAB MUST conserver l’effet Git et le paquet acquis lors d’une interruption de la seule release Debian GitHub. Il MUST vérifier la provenance et l’état du reçu avant sa continuation.

#### Scenario: Release absente avec tag et paquet attestés

- **WHEN** la lecture authentifiée atteste le tag, l’absence de la release et la concordance du paquet et des effets locaux
- **THEN** CAB MUST pouvoir reprendre la seule release sur le même reçu après vérification de la même preuve au worker.
- **AND** CAB MUST conserver le commit, le build et les releases déjà acquises.

#### Scenario: Release ou asset concurrent

- **WHEN** l’inventaire ou les références divergent de la preuve admise, ou un asset différent apparaît
- **THEN** CAB MUST protéger l’effet initial et préserver l’asset observé.

#### Scenario: Répétition de la même demande

- **WHEN** une demande reçue de nouveau correspond à la même admission durable
- **THEN** CAB MUST restituer cette admission et son reçu.
