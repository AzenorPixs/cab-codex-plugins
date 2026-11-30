## ADDED Requirements

### Requirement: Entrée hors cache dans les vues du cycle

Les vues et cumuls du cycle MUST présenter dans `Te` les tokens d’entrée non
relus dans le cache, par rôle. Les compteurs natifs associés et les bases
tarifaires MUST rester disponibles pour les traitements qui les utilisent.

#### Scenario: Les lectures Codex dépassent l’entrée hors cache

- **WHEN** Codex rapporte 10 000 tokens d’entrée, 8 000 lectures et 500 écritures dans le cache
- **THEN** CAB affiche 2 000 dans `Te`, 8 000 dans `Tr` et 500 dans `Tw`
- **AND** CAB applique le tarif d’entrée à 1 500 tokens.

#### Scenario: Une mesure Codex est incomplète

- **WHEN** une mesure Codex d’un groupe ne fournit pas une paire cohérente d’entrée brute et de lectures du cache
- **THEN** l’entrée hors cache du groupe reste inconnue pour ce rôle.

#### Scenario: Entrée OpenCode

- **WHEN** OpenCode fournit son compteur d’entrée distinct des lectures du cache
- **THEN** CAB utilise cette valeur dans `Te` sans déduire les lectures.
