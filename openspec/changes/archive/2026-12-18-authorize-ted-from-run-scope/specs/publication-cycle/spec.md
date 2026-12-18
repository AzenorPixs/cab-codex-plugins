## ADDED Requirements

### Requirement: Report TED à partir des preuves du consommateur actif

CAB MUST permettre la revue et le report TED sur la preuve technique de la révision active. Les preuves supplémentaires déclarées dans le contrat de livraison MUST être vérifiées selon leur propre étape.

#### Scenario: Consommateur actif vérifié sans navigateur

- **WHEN** le consommateur atteste les empreintes attendues et les contrôles techniques déclarés réussissent
- **THEN** CAB MUST admettre la revue TED sans exiger une exécution navigateur par l’agent.
- **AND** le report MUST vérifier de nouveau la même révision et les préimages des sources.
