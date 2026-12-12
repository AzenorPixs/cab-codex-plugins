## ADDED Requirements

### Requirement: Raccourcis vers les changes depuis les spécifications du projet

La ligne « Spécifications » du bloc Projet MUST afficher après le logo,
lorsqu’il est présent, les compteurs courants des changes ouverts et
archivés du projet au format `(ouverts / archivés)`.

#### Scenario: Destination d’un compteur connu

- **GIVEN** le logo de l’outil de spécification est affiché et le compteur est connu, y compris une valeur de zéro
- **WHEN** l’utilisateur active le premier ou le second compteur
- **THEN** CAB MUST ouvrir le tableau des changes du même projet sur l’onglet « Ouverts » ou « Archivés » respectivement

#### Scenario: Compteur inconnu ou logo absent

- **WHEN** un compteur du projet est inconnu
- **THEN** CAB MUST afficher « Inconnu » à sa position
- **AND** CAB MUST omettre le couple de compteurs si aucun logo de spécification n’est affiché
