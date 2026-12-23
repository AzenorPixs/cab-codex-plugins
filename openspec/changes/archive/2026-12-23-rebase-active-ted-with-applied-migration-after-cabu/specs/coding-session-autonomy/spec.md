## ADDED Requirements

### Requirement: Reprendre une migration TED appliquée avant report après CABU

CAB MUST préserver les reçus, fichiers et points de restauration d’une migration TED PostgreSQL additive, attestée appliquée avant report, pendant une installation CABU compatible avec le schéma acquis. CAB MUST réintégrer la migration dans le nouveau candidat du même RUN et vérifier son inscription dans le registre Django.

#### Scenario: Reprendre après installation sous schéma acquis

- **WHEN** la nouvelle installation correspond au paquet attesté et les preuves de la migration, du schéma et des préimages concordent
- **THEN** CAB conserve les données et le point de restauration antérieur, et sépare le nouveau point
- **AND** CAB vérifie la migration acquise en lecture seule sans rejouer le DDL

#### Scenario: Protéger une reprise divergente ou incertaine

- **WHEN** la preuve, l’inscription Django, le schéma ou le fichier diffère de la révision attestée, ou qu’une opération reste indéterminée
- **THEN** CAB refuse la reprise et conserve les données et reçus existants
