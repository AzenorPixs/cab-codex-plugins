## ADDED Requirements

### Requirement: Report individuel d’une contribution TED Web partagée

CAB MUST lier le report au RUN, à sa contribution exacte, à ses contrôles actifs, à sa revue et à la génération commune correspondante. Le report MUST utiliser les réservations et préimages source du RUN. Il MUST vérifier la génération active avant écriture et conserver la référence au reçu commun.

#### Scenario: Reporter deux contributions qualifiées

- **WHEN** les recettes individuelles et les revues acceptent la même génération commune
- **THEN** CAB MUST reporter dans chaque RUN uniquement les fichiers autorisés de sa contribution
- **AND** chaque RUN MUST pouvoir suivre son propre cycle de publication

#### Scenario: Une preuve ne correspond plus au report

- **WHEN** la preuve provient d’une copie privée, d’un autre RUN, ou d’une génération qui a changé depuis la revue
- **THEN** CAB MUST refuser le report et conserver la preuve avec son identité d’origine
