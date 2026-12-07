## ADDED Requirements

### Requirement: Réévaluation de l’état déclaré d’un projet

CAB MUST restituer l’état déclaré et les observations révisées avec les
candidats corroborés même quand la clé existe. Le LLM MUST confronter les
faits à l’échelle du projet et motiver l’état proposé. L’observation et le
diagnostic MUST rester en lecture seule.

#### Scenario: Jalon déclaré et preuves nouvelles
- **GIVEN** un état déclaré et des preuves observables liées au projet
- **WHEN** la réévaluation est demandée
- **THEN** CAB restitue l’état déclaré, les candidats et la révision de leurs observations.
- **AND** le LLM explique un écart ou confirme le jalon.

### Requirement: Autorisation et enregistrement d’une transition d’état

CAB MUST exiger une autorisation d’écriture tracée qui lie projet, codeur,
états de départ et d’arrivée et révision des observations. CAB MUST refuser
une valeur identique, une source ambiguë, une preuve non corroborée ou une
dérive. Il MUST vérifier puis remplacer uniquement l’affectation existante
et resynchroniser sa projection depuis `project.env`.

#### Scenario: Transition autorisée et corroborée
- **GIVEN** un état déclaré, un candidat motivé et une autorisation enregistrée pour cette révision
- **WHEN** le codeur autorisé soumet la transition
- **THEN** CAB contrôle de nouveau les preuves, écrit conditionnellement la valeur et restitue un reçu sur la projection confirmée.

#### Scenario: Concurrence et reprise du même reçu
- **WHEN** la source ou les observations changent avant l’écriture
- **THEN** CAB MUST refuser l’écriture et permettre une nouvelle observation.
- **AND** le même identifiant MUST restituer la transition déjà constatée sans réécrire le fichier.
