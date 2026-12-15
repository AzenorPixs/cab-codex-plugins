## ADDED Requirements

### Requirement: Reprise d’un index hérité avant publication

CAB MUST prouver l’identité du projet, du change, de la session native et de l’acteur ainsi que l’usage de l’index par le RUN qui reprend la publication.

#### Scenario: Le RUN successeur a utilisé l’index

- **WHEN** la clôture du RUN initial et un effet Git attestent la réutilisation de l’index par le RUN successeur
- **THEN** CAB MUST lier ces preuves à l’aperçu et les revérifier sous verrou à l’application

#### Scenario: Bilan archivé retiré avec entrée partagée résiduelle

- **WHEN** le bilan de clôture, le déplacement de l’archive et l’inventaire du Nettoyage prouvent le retrait du même blob
- **THEN** CAB MUST écarter le bilan du candidat privé et conserver les preuves de l’entrée partagée
- **AND** CAB MUST refuser l’application si l’empreinte, le retrait ou l’origine diverge

#### Scenario: Bail du changelog expiré avant réparation

- **WHEN** l’expiration cite l’ancien index et que la réparation préserve le changelog soumis et son entrée Git
- **THEN** CAB MUST rattacher une nouvelle preuve à la même tentative et conserver l’observation originale
- **AND** CAB MUST permettre la reprise de Publication sur le même RUN si les autres gardes restent satisfaites
