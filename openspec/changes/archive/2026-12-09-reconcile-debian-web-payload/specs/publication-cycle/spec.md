## ADDED Requirements

### Requirement: Versionnage CICDF à partir des sources qualifiées

Une livraison CICDF du cycle Publication MUST prendre sa version depuis les sources préparées et leurs reçus. Les opérations du RUN MUST conserver les octets du project.env principal.

#### Scenario: Construction avec la version attestée
- **WHEN** la version d’une publication CICDF est préparée et qualifiée
- **THEN** CAB vérifie le reçu de préparation et le digest de la configuration principale
- **AND** CAB transmet la version attestée au build du commit gelé et à la publication sans modifier project.env.

#### Scenario: Ancienne copie locale d’une livraison sans projection
- **WHEN** un fichier local non indexé concorde avec sa version antérieure à une livraison CAB dont la projection reste en attente
- **THEN** CAB conserve le fichier du commit déjà publié dans le candidat CICDF si la chaîne de livraisons et les empreintes concordent
- **AND** les écritures qualifiées du RUN, les entrées indexées et les autres modifications admissibles restent dans le périmètre CICDF.
