## ADDED Requirements

### Requirement: Compteurs vérifiables des faits de progression du projet

CAB MUST conserver dans `projects` les compteurs de publications d’images et
de paquets, de changes ouverts et archivés, ainsi que la source, la couverture,
la date et la révision des observations. Les publications prouvées MUST être
dédupliquées par cible, version et identité d’artefact. CAB MUST distinguer
une couverture insuffisante de zéro publication ou zéro change ouvert.

#### Scenario: Alias et publication rejouée
- **WHEN** une image vérifiée est observée avec plusieurs alias ou lors d’un rejeu
- **THEN** une même publication prouvée ne compte qu’une fois.

#### Scenario: Source inaccessible
- **WHEN** l’inventaire est indisponible
- **THEN** CAB MUST exposer l’inconnue et ne MUST NOT traiter l’absence de preuve comme un compteur nul.
