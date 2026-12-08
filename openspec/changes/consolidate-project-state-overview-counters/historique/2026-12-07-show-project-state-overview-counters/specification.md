## MODIFIED Requirements

### Requirement: Affichage de l’état du projet

Le bloc Projet MUST afficher la ligne « État » juste après « Version » avec
le libellé français court de l’état ou « À déterminer ». La valeur MUST
ouvrir un Overview en lecture seule avec les codes anglais à gauche, leur
description française alignée à droite et la ligne courante en gras et
surlignée. Les mises à jour Electric MUST actualiser la valeur et la ligne
courante même lorsque l’Overview est ouvert.

#### Scenario: Affichage et actualisation

- **GIVEN** un projet à l’état `specification_complete`
- **WHEN** l’utilisateur ouvre l’Overview et que la projection passe à `changes_declared`
- **THEN** le bloc affiche « Changes déclarés » et la ligne `changes_declared` porte la mise en évidence.

#### Scenario: Compteurs visibles et actualisés
- **GIVEN** un projet dont CAB a observé les publications et les changes
- **WHEN** l’utilisateur ouvre l’Overview de l’état du projet
- **THEN** CAB MUST afficher les quatre compteurs de publications Docker et de paquets, puis des changes ouverts et archivés.
- **AND** Electric MUST actualiser les valeurs même lorsque l’Overview est ouvert.
- **AND** une valeur inconnue MUST s’afficher comme « Inconnu », et un zéro vérifié comme « 0 ».
