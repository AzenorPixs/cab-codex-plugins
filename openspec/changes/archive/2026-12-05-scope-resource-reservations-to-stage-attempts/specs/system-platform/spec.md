## MODIFIED Requirements

### Requirement: Index Git isolé par session

CAB MUST lier chaque connexion MCP à son RUN natif vérifié et refuser les opérations Git pour un autre RUN. CAB MUST réserver les fichiers avant modification, refuser les réservations concurrentes d’un même chemin, gérer un index isolé par session et refuser l’indexation lorsque l’attribution ou l’état est incertain.

#### Scenario: Réservation et restitution par profil

- **WHEN** une session écrit un fichier
- **THEN** le profil par tentative exige sa réservation à l’ouverture du passage qui l’écrit
- **AND** le profil historique conserve la restitution dès la fin de l’écriture

#### Scenario: Restitution d’une écriture avant qualification

- **WHEN** une écriture est terminée et le bail est restitué à la frontière de tentative ou selon le profil historique
- **THEN** CAB conserve son empreinte et exige pour l’indexation ultérieure la qualification de la révision, des octets identiques à la preuve et l’absence de réservation étrangère

#### Scenario: Tests et lectures des sources

- **WHEN** un agent lit des fichiers du projet, y compris lors d’un test local
- **THEN** il ne réserve aucun fichier pour ces lectures et lit l’arbre projet en lecture seule dans le sandbox
- **AND** les nouveaux fichiers de test restent sous /tmp ou dans le banc Debian 13 Docker ou LXC qualifié
- **AND** les fichiers de test restent exclus des réservations et de l’indexation CAB

#### Scenario: Échéance du verrou d’écriture

- **WHEN** un verrou d’écriture reste actif
- **THEN** CAB avertit le propriétaire une minute avant l’échéance de cinq minutes
- **AND** les restitutions suivent les règles d’avis du registre des réservations

#### Scenario: Deux sessions et fichier partagé

- **WHEN** deux sessions préparent des fichiers distincts ou revendiquent un même fichier
- **THEN** leurs index restent distincts et CAB refuse une attribution concurrente ambiguë
- **AND** les éditeurs extérieurs conservent les droits accordés par le système

#### Scenario: Archivage du change

- **WHEN** le change est archivé avant la fin de sa livraison
- **THEN** CAB conserve les index nécessaires et leurs preuves jusqu’au résultat confirmé

#### Scenario: Préservation des objets de session

- **WHEN** une étape validée est indexée
- **THEN** CAB protège l’arbre Git et son commit de base par des références internes non publiées jusqu’à la livraison confirmée et au retrait contrôlé de l’index
