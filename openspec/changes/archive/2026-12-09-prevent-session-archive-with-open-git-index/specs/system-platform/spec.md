## MODIFIED Requirements

### Requirement: Archivage des sessions validées

CAB MUST proposer l’archivage des sessions CLOSED dont la clôture est prouvée.
Un index Git OPEN associé au change et à la session du RUN MUST empêcher cet
archivage. CAB MUST revérifier l’état sous verrou avant de créer l’archive.
Une table dédiée MUST conserver reçu et identité, RUN, SID et relations. Les
sessions archivées MUST quitter la liste courante et rester consultables dans
l’onglet Archivées de la page Sessions de leur projet.

#### Scenario: Session CLOSED validée archivée

- **WHEN** un utilisateur autorisé confirme l’archivage d’une session admissible
- **THEN** CAB conserve un reçu unique, préserve les liens et affiche la session dans l’onglet Archivées

#### Scenario: Session protégée non prouvée ou accès croisé

- **WHEN** une clôture n’est pas prouvée ou le projet n’est pas autorisé
- **THEN** CAB refuse l’archivage sans altérer les protections

#### Scenario: Clôture prouvée avec index ouvert

- **WHEN** le RUN est CLOSED et son index Git est OPEN, même sans réservation active
- **THEN** CAB refuse l’archivage et indique l’identifiant et l’état de l’index concerné

#### Scenario: Index rouvert après l’évaluation

- **WHEN** l’index redevient OPEN entre l’évaluation et la confirmation
- **THEN** CAB refuse la création de l’archive sur la preuve devenue obsolète

#### Scenario: Index sans état ouvert

- **WHEN** l’index est RELEASED, RETIRED ou absent
- **THEN** CAB applique les autres conditions d’archivage et conserve les reçus antérieurs
