## ADDED Requirements

### Requirement: Contrôle commun de projection à la clôture

L’ouverture et le scellement de la clôture MUST utiliser le contrôle commun de projection de la livraison. Une projection divergente ou indisponible MUST conserver son diagnostic et suspendre la clôture.

#### Scenario: Projection synchronisée
- **WHEN** la projection de la livraison satisfait le contrôle commun
- **THEN** l’ouverture et le scellement MUST poursuivre leurs validations normales.

#### Scenario: Projection divergente
- **WHEN** le contrôle commun signale une divergence de projection
- **THEN** l’ouverture et le scellement MUST protéger la clôture et conserver le diagnostic.
