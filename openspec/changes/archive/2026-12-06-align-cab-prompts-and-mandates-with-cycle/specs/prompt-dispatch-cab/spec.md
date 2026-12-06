## ADDED Requirements

### Requirement: Procédures compatibles avec le profil de session CAB

Les prompts de codage MUST suivre l’ordre du profil enregistré. Les exemples de cadrage versionné MUST déclarer les prompts dans `action_prompts` et les mandats de RUN dans `mandates`. La mise à niveau des documents distribués MUST préserver les révisions locales divergentes.

#### Scenario: Clôturer un change dans le profil courant

- **WHEN** les tâches et la résolution du blocage sont prouvées et l’archive est vérifiée à l’étape 9
- **THEN** le bilan obsolète et ses références sont traités à l’étape 10 avant la Publication de l’étape 11
- **AND** CAB produit les rapports statistiques à l’étape 12 et ces rapports ne conditionnent pas le Nettoyage.

#### Scenario: Cadrer une livraison de projet avec SCM

- **WHEN** un développeur demande SCM et CICDF avec CABU
- **THEN** le cadrage déclare SCM comme prompt, CAB et CICDF comme mandats du RUN et CABU comme activation extérieure au cycle après clôture.
