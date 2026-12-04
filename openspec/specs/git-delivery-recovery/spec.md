# Reprise de la publication Git

## Purpose

Vérifier le contrat dès le cadrage d’une publication Git et permettre la
reprise d’un refus certain en préservant les preuves du RUN.

## Requirements

### Requirement: Cadrage de la publication Git

CAB MUST exiger un contrat de type livraison lorsqu’un RUN porte GIT ou GITF.

#### Scenario: Contrat incompatible

- **WHEN** la création d’un RUN associe GIT ou GITF à un contrat autre que livraison
- **THEN** CAB MUST refuser l’ouverture du RUN.

### Requirement: Reprise d’un refus de contrat avant publication Git

CAB MUST permettre à l’administrateur local de corriger la nature d’un RUN
direct archivé et refusé avant livraison, sur preuve du refus et après
validation de la révision figée, de l’archive et de l’index isolé.

#### Scenario: Refus certain

- **WHEN** CAB vérifie le refus terminal lié au contrat et l’absence de livraison ou d’effet Git non résolu
- **THEN** CAB MUST corriger le type vers livraison, conserver le refus, les preuves, l’archive et l’index, puis attendre une demande distincte de publication.

#### Scenario: Effet incertain ou état divergent

- **WHEN** les preuves du refus manquent, un effet est indéterminé ou l’état vérifié a changé
- **THEN** CAB MUST refuser la reprise et préserver les données du RUN.
