## ADDED Requirements

### Requirement: Activation des forges par projet

CAB MUST conserver un réglage d’activation pour chaque forge distante du projet. Une forge à 0 MUST être exclue des opérations distantes et de la projection des observations courantes. Les paramètres et les reçus historiques MUST rester disponibles.

#### Scenario: Désactivation d’une forge configurée

- **WHEN** un administrateur enregistre le réglage 0 dans l’éditeur de sa forge
- **THEN** les opérations automatiques et manuelles MUST omettre cette forge ou refuser une demande qui la cible directement avant tout accès distant.
- **AND** les autres forges actives du projet restent utilisables.

#### Scenario: Activation avec une configuration invalide

- **WHEN** l’administrateur demande l’activation d’une forge dont les paramètres ou l’accès ne peuvent être validés
- **THEN** la forge MUST rester à 0 et l’éditeur MUST indiquer que la demande n’a pas activé la forge.

#### Scenario: Configuration antérieure

- **WHEN** une forge utilisable n’a pas de réglage d’activation enregistré
- **THEN** CAB MUST conserver son état actif jusqu’à une désactivation ou à la constatation d’une configuration invalide.
