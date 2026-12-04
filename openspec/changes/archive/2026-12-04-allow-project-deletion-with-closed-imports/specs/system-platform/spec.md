## ADDED Requirements

### Requirement: Purge des RUN importés lors d’une suppression complète

CAB MUST distinguer la protection d’import d’un RUN dont la clôture est
vérifiable d’un RUN dont l’état terminal reste à établir.

#### Scenario: Suppression complète après la clôture prouvée d’un RUN importé

- **WHEN** l’administrateur choisit la purge CAB et la suppression du dossier et que CAB vérifie la clôture d’un RUN protégé par l’import historique
- **THEN** CAB MUST poursuivre la suppression si les autres vérifications réussissent. CAB MUST purger les enregistrements du RUN avec ceux du projet et préserver les instantanés SQLite hérités qui peuvent contenir plusieurs projets.
