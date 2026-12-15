## ADDED Requirements

### Requirement: Base d’un index ouvert avant le premier commit

CAB MUST rapprocher l’index privé ouvert avant le premier commit à partir des preuves de création du commit, des arbres Git et des écritures qualifiées du RUN. Toute divergence non expliquée MUST bloquer l’application.

#### Scenario: Premier commit créé par CAB

- **WHEN** CAB crée le premier commit d’un dépôt dont un RUN actif possède déjà un index ouvert
- **THEN** CAB MUST pouvoir rattacher l’index admissible à ce commit en préservant les entrées qualifiées et les écritures concurrentes

#### Scenario: Index existant avec base vide

- **WHEN** un administrateur demande la reprise d’un index ouvert sans base après le premier commit CAB
- **THEN** CAB MUST présenter en lecture seule les empreintes du premier commit, de l’index privé, de sa référence de conservation, de l’index partagé et des fichiers qualifiés concernés
- **AND** CAB MUST expliquer les déplacements et suppressions prouvés par les écritures de l’archivage OpenSpec
- **AND** CAB MUST revérifier ces éléments sous les verrous CAB et Git avant de produire un nouvel index rattaché à sa base
- **AND** CAB MUST conserver l’index original et restituer un reçu durable pour la même demande

#### Scenario: État incompatible avec la reprise

- **WHEN** la tête, l’index, une preuve de fichier ou une référence distante ne concorde plus avec l’aperçu, ou qu’une livraison ou un effet non réconcilié existe
- **THEN** CAB MUST refuser l’application et conserver les index, les fichiers et les reçus observés
