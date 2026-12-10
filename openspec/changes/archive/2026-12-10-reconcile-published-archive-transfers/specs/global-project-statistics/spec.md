## ADDED Requirements

### Requirement: SGS après projection vérifiée d’un retrait Git

CAB MUST réconcilier SGS sur le même reçu après avoir vérifié l’ensemble
du delta publié, y compris les amendements des archives partielles.

#### Scenario: Projection interrompue après disparition de l’origine

- **WHEN** l’archive retirée a déjà disparu mais que le report n’est pas encore vérifié
- **THEN** CAB MUST revérifier le delta avant de déclarer SGS réconcilié.
