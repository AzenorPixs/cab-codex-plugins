## ADDED Requirements

### Requirement: Alignement final des versions TED

Après le report attesté d’un RUN TED, CAB MUST vérifier à la clôture que le déploiement et les sources ont la même version effective. CAB MUST réutiliser la version choisie par le RUN, maintenir la réservation du déploiement jusqu’à la clôture et préserver la protection des artefacts installés.

#### Scenario: Incrément avec ou sans livraison

- **WHEN** un RUN TED qualifié a reporté les fichiers validés et sa politique prévoit un incrément
- **THEN** CAB MUST appliquer et relire la version retenue dans les sources et sur l’hôte. Pour le catalogue CAB, une version effective liée au déploiement peut avancer indépendamment du manifeste installé

#### Scenario: Conservation sous NV ou reprise

- **WHEN** NV est effectif, ou l’alignement a été interrompu après une première écriture
- **THEN** CAB MUST conserver la version initiale sous NV ou poursuivre vers la même version retenue si les valeurs observées appartiennent à cette transition. Une valeur étrangère MUST empêcher la clôture
