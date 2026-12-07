## ADDED Requirements

### Requirement: Attribution des écritures au mandat GIT

GIT MUST autoriser la prise en charge d’un chemin admissible du mandat que le RUN modifie effectivement, y compris si son contenu était déjà modifié ou indexé. CAB MUST publier le contenu final complet de ce chemin. CAB MUST comparer les contenus à l’entrée et à la fin de l’écriture, exclure les chemins restés intacts et vérifier que les écritures du RUN figurent dans son index avant le commit.

#### Scenario: Fichier du RUN avec des modifications préexistantes

- **WHEN** la session modifie un fichier cadré déjà modifié localement
- **THEN** CAB indexe le contenu complet validé et le publie sur les forges sous le mandat GIT
- **AND** un autre fichier préexistant laissé intact conserve son état

#### Scenario: Fichier retouché déjà indexé en commun

- **WHEN** le RUN GIT retouche un fichier inscrit à l’index commun avant sa réservation
- **THEN** CAB publie le contenu validé si l’entrée commune est restée identique à sa capture
- **AND** CAB préserve les entrées de l’index commun hors publication

#### Scenario: Protection d’un chemin ou de sa preuve

- **WHEN** la réservation appartient à une autre session, une écriture reste à indexer ou l’index commun a changé depuis sa capture
- **THEN** CAB refuse l’opération concernée avec un diagnostic avant modification des références Git
