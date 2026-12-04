## ADDED Requirements

### Requirement: Corpus de prompts CAB indépendant de DEVOPS.md

Les prompts distribués, leur index et leurs références de coordination MUST
être dépourvus de renvoi à DEVOPS.md. Les références entre procédures MUST
désigner le catalogue CAB. Le cadrage d'environnement et les autorisations
MUST suivre les règles applicables au projet réel.

#### Scenario: Charger un cadrage de codage depuis le catalogue
- **WHEN** une procédure CAB actuelle renvoie à un autre prompt ou au cadrage codeur
- **THEN** l'agent résout la référence depuis CAB sans consulter un fichier projet pour localiser la procédure.
