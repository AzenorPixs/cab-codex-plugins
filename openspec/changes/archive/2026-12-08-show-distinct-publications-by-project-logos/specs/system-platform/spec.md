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


#### Scenario: Compteurs près des logos de publication
- **GIVEN** un logo de publication Docker ou de paquets affiché dans le bloc Projet
- **WHEN** la projection Electric du projet fournit ou actualise le compteur associé
- **THEN** CAB MUST afficher la valeur entre parenthèses près du logo, en accord avec l’Overview.
- **AND** CAB MUST conserver le lien du logo et afficher « Inconnu » pour une valeur indisponible.

## ADDED Requirements

### Requirement: Inventaire courant dédupliqué des artefacts du projet

CAB MUST projeter dans PostgreSQL et via Electric les totaux d’artefacts
encore disponibles sur les forges. Le bloc Projet et l’Overview MUST
afficher ces totaux. CAB MUST dédupliquer les paquets par nom et version et
les images Docker par digest. Si une source nécessaire est incomplète,
le total courant MUST être inconnu.

#### Scenario: Rétention sur une puis toutes les forges
- **GIVEN** un même paquet ou digest disponible sur deux forges
- **WHEN** la rétention le retire d’une forge, puis de la dernière
- **THEN** CAB MUST le compter une seule fois tant qu’une forge le rend disponible, puis le retirer du total après observation.
- **AND** CAB MUST conserver ses preuves et son compteur historiques.
