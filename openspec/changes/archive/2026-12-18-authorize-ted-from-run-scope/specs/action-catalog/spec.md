## ADDED Requirements

### Requirement: Autorité du cadrage TED initial

L’invocation explicite de TED MUST valoir autorisation pour les opérations TED admises par le cadrage du RUN. CAB MUST appliquer cette autorité à tous ses profils TED compatibles avec la cible déclarée.

#### Scenario: Effet TED inclus dans le cadrage

- **WHEN** une opération respecte l’identité, la cible, les droits et les chemins du mandat TED initial
- **THEN** CAB MUST produire les autorisations et plans techniques nécessaires sans exiger une nouvelle validation humaine.

#### Scenario: Effet TED hors cadrage

- **WHEN** la cible, les chemins ou les effets dépassent ceux du mandat
- **THEN** CAB MUST refuser l’opération et indiquer le périmètre divergent.
