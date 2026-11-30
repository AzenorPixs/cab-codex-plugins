# direct-coding-visibility Specification

## Purpose
Rendre visibles dans le Web Monitor les sessions de codage directes authentiques, tout en conservant la continuité SGS et l’autonomie du codage.

## Requirements

### Requirement: Visibilité CAB des sessions directes
SCM, CISM et ISM MUST rattacher leur session native réelle au profil direct
CAB avant codage, selon l’interface distribuée prise en charge pour leur agent.
Ils MUST conserver identités et liaison pour la reprise et appliquer la
clôture du seul RUN éligible. Une identité ou capacité essentielle absente MUST
être signalée sans donnée inventée ni codage hors CAB ; aucun pilotage
OpenCode MUST être activé par ce rattachement direct.

#### Scenario: Session directe enregistrée
- **WHEN** les identités du projet, du change, du RUN et de la session native sont connues
- **THEN** le prompt obtient le rattachement CAB réel et sa visibilité vérifiée sans activer de pilotage

#### Scenario: SGS indisponible
- **WHEN** le service nécessaire au rattachement CAB est indisponible
- **THEN** la session signale l’exception et poursuit le diagnostic autorisé sans commencer le codage hors CAB

#### Scenario: Agrégat statistique global indisponible
- **WHEN** seul le rapport global SGS échoue après rattachement CAB effectif
- **THEN** les unités autorisées continuent, les mesures absentes restent inconnues et aucune reconstruction globale n’est implicite
