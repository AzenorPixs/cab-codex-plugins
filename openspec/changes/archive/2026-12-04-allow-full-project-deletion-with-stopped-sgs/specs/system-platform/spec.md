## ADDED Requirements

### Requirement: Suppression complète après indexation SGS interrompue

CAB MUST permettre la suppression complète si le seul blocage est un reçu
SGS incertain d’un job arrêté qui concerne exclusivement l’indexation de
`STATISTICS.md` dans le projet à effacer. CAB MUST réévaluer ces conditions
avant l’effet et empêcher l’admission d’un nouveau job SGS pendant la
suppression. Les autres protections de la suppression restent applicables.

#### Scenario: Suppression de CAB et du dossier

- **WHEN** l’administrateur confirme les deux choix et que le seul blocage est le reçu d’un job SGS arrêté limité à l’indexation de `STATISTICS.md`
- **THEN** CAB MUST supprimer le projet et son dossier sans lire, réconcilier ni réindexer le rapport, quel que soit son contenu

#### Scenario: Effet SGS toujours protégé

- **WHEN** le dossier doit être conservé, un job SGS est actif ou son effet ne se limite pas à l’indexation du rapport global du projet
- **THEN** CAB MUST conserver la protection applicable et refuser la suppression tant que le blocage persiste
