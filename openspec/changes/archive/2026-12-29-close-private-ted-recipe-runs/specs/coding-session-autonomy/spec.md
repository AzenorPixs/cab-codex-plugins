## ADDED Requirements

### Requirement: Clôture d’une recette TED privée

CAB MUST permettre à un RUN direct de recette TED privée déclaré dès son admission de qualifier un candidat et de se terminer en `TERMINÉ` avec un rapport canonique et une archive de session. La clôture MUST être fondée sur les reçus de la révision privée et sur la restitution de l’atelier.

#### Scenario: Terminer la qualification d’un candidat privé

- **GIVEN** le RUN est cadré pour une recette privée avec des contrôles locaux couvrant ses critères
- **WHEN** les contrôles réussissent sur le même candidat et l’atelier est restitué
- **THEN** CAB MUST sceller les preuves, générer le rapport par RUN et archiver la session après la clôture native
- **AND** le portail actif MUST rester en service sur sa révision en cours et CAB MUST NOT exiger de report source ni de change OpenSpec fictif

#### Scenario: Refuser une preuve devenue périmée

- **WHEN** le candidat, les sources, la politique ou les reçus applicables divergent avant la clôture
- **THEN** CAB MUST empêcher le scellement ou la clôture et conserver les preuves antérieures
