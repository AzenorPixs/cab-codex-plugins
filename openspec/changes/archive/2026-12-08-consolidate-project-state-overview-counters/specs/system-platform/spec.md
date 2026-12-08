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

### Requirement: Compteurs vérifiables des faits de progression du projet

CAB MUST conserver dans `projects` les compteurs de publications d’images et
de paquets, de changes ouverts et archivés, ainsi que la source, la couverture,
la date et la révision des observations. Les publications d’images MUST être dédupliquées par cible, version et identité d’artefact.
Le compteur de paquets MUST compter chaque couple nom et version une seule fois, toutes forges confondues. CAB MUST distinguer
une couverture insuffisante de zéro publication ou zéro change ouvert.

#### Scenario: Alias et publication rejouée
- **WHEN** une image vérifiée est observée avec plusieurs alias ou lors d’un rejeu
- **THEN** une même publication prouvée ne compte qu’une fois.

#### Scenario: Source inaccessible
- **WHEN** l’inventaire est indisponible
- **THEN** CAB MUST exposer l’inconnue et ne MUST NOT traiter l’absence de preuve comme un compteur nul.

### Requirement: Réutilisation des reçus vérifiés de publication de paquets

CAB MUST rapprocher des inventaires les reçus de paquets dont le nom, la
version et l’empreinte sont vérifiés. CAB MUST conserver les preuves par
cible, paquet et version. Le total et le minimum vérifié MUST dédupliquer
par paquet et version, toutes forges confondues. L’observation MUST exposer
le minimum vérifié et les identités historiques sans cible corroborée. Un total dont
la couverture est incomplète MUST rester inconnu.

#### Scenario: Inventaire courant et preuve d’une publication retirée
- **GIVEN** deux preuves de la même publication et un reçu vérifié d’une ancienne publication encore rattachée à la cible
- **WHEN** CAB projette les publications du projet
- **THEN** la première publication ne compte qu’une fois et l’ancienne conserve sa place dans l’historique.

#### Scenario: Cible historique non rattachée
- **GIVEN** un reçu historique vérifié dont la cible ne peut être corroborée ni rapprochée d’une identité observée
- **WHEN** CAB calcule les compteurs
- **THEN** il expose le minimum vérifié et la preuve séparément et conserve le total exhaustif inconnu.

#### Scenario: Dépôt cible avec une branche déclarée
- **GIVEN** une branche de forge déclarée dans `project.env` et un reçu vérifié dont la signature couvre cette branche
- **WHEN** CAB observe le projet à partir du fichier source
- **THEN** la branche participe à la vérification de la signature et le reçu corroboré entre dans le minimum vérifié.

#### Scenario: Même paquet sur plusieurs forges et versions distinctes
- **GIVEN** le même paquet à la même version sur Forgejo et GitHub, et une seconde version publiée sur une seule forge
- **WHEN** CAB projette le compteur du projet
- **THEN** le compteur affiche deux paquets publiés distincts si les sources sont complètes.
- **AND** les preuves conservent les trois associations entre versions et destinations.

### Requirement: Vérification du portail installé pour les compteurs du projet

Le paquet Debian de CAB MUST servir ensemble le frontend de l’Overview et
le runtime qui projette les compteurs. Après installation, la version
active MUST permettre de vérifier l’affichage des quatre valeurs du projet.

#### Scenario: Installation après une publication Git
- **GIVEN** la révision qualifiée de l’Overview
- **WHEN** la livraison du paquet et son activation sont vérifiées
- **THEN** le portail servi permet d’ouvrir l’Overview sur un projet et d’y lire les quatre compteurs projetés.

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
