## MODIFIED Requirements

### Requirement: Détermination conjointe de l’état initial

CAB MUST évaluer un projet READY à sa déclaration et lors de ses recalculs
pertinents. CAB MUST initialiser automatiquement PROJECT_STATE si la clé est
absente et qu’un seul état est corroboré sans valeur par défaut. CAB MUST
vérifier la fraîcheur des preuves, écrire sur la révision du fichier observé,
préserver le contenu existant, confirmer l’écriture, synchroniser la
projection et journaliser l’état avec la révision des observations.

#### Scenario: Projet enregistré avec un seul état corroboré

- **GIVEN** un projet READY, une clé absente et un unique état corroboré par les preuves actuelles
- **WHEN** la réconciliation CAB recalcule ce projet
- **THEN** CAB ajoute la déclaration au fichier source sur sa révision observée, journalise et synchronise la valeur vérifiée
- **AND** un recalcul sur les mêmes preuves conserve la valeur sans réémettre l’initialisation.

#### Scenario: Nouveau projet READY

- **GIVEN** un projet fraîchement déclaré
- **WHEN** le projet est READY et son fichier lisible
- **THEN** CAB évalue l’état initial
- **AND** si les preuves sont insuffisantes, CAB le réévalue au prochain recalcul pertinent.

#### Scenario: Proposition corroborée

- **GIVEN** une clé absente et une proposition motivée concordant avec les observations CAB
- **WHEN** le LLM soumet la décision motivée pour cette révision, y compris si plusieurs candidats sont corroborés
- **THEN** CAB ajoute la déclaration au fichier source et synchronise la valeur vérifiée.

#### Scenario: Absence d’accord ou source modifiée

- **WHEN** la source est indisponible, les preuves sont insuffisantes ou ambiguës, une affectation valide, invalide ou dupliquée est présente, ou la révision a changé
- **THEN** CAB préserve la source et rend le motif consultable, en laissant l’état indéterminé lorsque la clé était absente
- **AND** après un changement de révision, toute nouvelle tentative repose sur une nouvelle lecture du fichier et une réévaluation des preuves.
