## MODIFIED Requirements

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
