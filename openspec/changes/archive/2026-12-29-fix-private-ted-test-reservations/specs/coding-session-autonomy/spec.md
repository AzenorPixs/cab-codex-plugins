## MODIFIED Requirements

### Requirement: Préparation concurrente des candidats TED Web

CAB MUST permettre à plusieurs RUN autorisés pour la même cible `active-web` de préparer et tester chacun une révision privée lorsqu’ils choisissent le parcours concurrent. Le parcours MUST couvrir le Web et le runtime CAB sous schéma stable. La préparation privée MUST NOT conférer un droit d’écriture sur le déploiement actif.

#### Scenario: Préparer deux candidats pour la même cible

- **GIVEN** deux RUN disposent chacun d’un atelier et de sources cadrées
- **WHEN** ils demandent un prévol concurrent pour le même portail
- **THEN** CAB MUST permettre la préparation et les essais sur chaque révision privée même si le portail est réservé par un autre RUN
- **AND** CAB MUST distinguer la preuve du candidat et la preuve du consommateur actif

#### Scenario: Exécuter un test du candidat privé

- **WHEN** CAB admet un test sur la révision privée d’un candidat préparé
- **THEN** CAB MUST fixer lui-même la cible et l’empreinte de l’essai, puis permettre son lancement sans réservation du portail
- **AND** CAB MUST vérifier l’empreinte à l’exécution et distinguer le reçu privé d’un reçu sur le service actif
- **AND** CAB MUST refuser l’exécution si le candidat a changé ou n’est plus privé

#### Scenario: Le déploiement avance pendant l’attente

- **WHEN** une autre génération a été attestée avant la bascule du candidat
- **THEN** CAB MUST vérifier une base source qui reproduit la génération active et reprendre les éditions dont les préimages concordent
- **AND** CAB MUST exiger une nouvelle qualification pour une révision modifiée et refuser tout conflit avant l’émission de la bascule

#### Scenario: Un plan modifie le schéma

- **WHEN** un plan concurrent tente de modifier le schéma PostgreSQL
- **THEN** CAB MUST refuser l’opération avant tout effet sur le déploiement
