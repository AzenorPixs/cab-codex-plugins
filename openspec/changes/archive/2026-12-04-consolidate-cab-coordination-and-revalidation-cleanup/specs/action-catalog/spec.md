## ADDED Requirements

### Requirement: Référence CAB active après évolution du corpus

CAB MUST faire pointer le contrat de coordination historique reconnu vers
le protocole distribué. L’index actif des mandats MUST publier la règle
commune d’atelier et de Nettoyage, en préservant ses entrées et leur ordre.
Les révisions des prompts et mandats modifiés MUST progresser.

#### Scenario: Catalogue déjà initialisé

- **WHEN** le catalogue contient une ancienne révision distribuée du contrat et un index actif ordonné localement
- **THEN** CAB MUST activer la référence au protocole et ajouter la règle à l’index sans modifier ses entrées
