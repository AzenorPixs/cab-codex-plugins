## MODIFIED Requirements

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

#### Scenario: Release Debian publiée et nettoyage GitHub indéterminé

- **WHEN** la release GitHub et les paquets sont attestés, et que seul le nettoyage GitHub est indéterminé
- **THEN** CAB MUST relire l’inventaire et lier au reçu d’origine les actifs à conserver et les suppressions encore admissibles selon la politique vérifiée
- **AND** CAB MUST limiter les effets aux assets obsolètes encore présents dont l’identité concorde
- **AND** CAB MUST conserver le commit, le tag, les envois, les builds, les releases et les reçus déjà acquis.

#### Scenario: Vérifier une rétention reprise

- **WHEN** les actifs à conserver sont présents et le nouvel inventaire confirme la rétention attendue
- **THEN** CAB MUST conserver la preuve de réconciliation et poursuivre les seules vérifications en attente de la livraison d’origine
- **AND** CAB MUST protéger l’effet si une observation diverge ou reste indéterminée.
