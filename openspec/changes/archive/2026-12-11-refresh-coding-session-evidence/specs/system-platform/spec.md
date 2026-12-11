## ADDED Requirements

### Requirement: Réactualisation guidée d’une session CAB

CAB MUST vérifier dans l’ordre le rattachement natif, les étapes, la durée, le coût, les tâches du change, la réconciliation Git et l’archivabilité du RUN sélectionné. CAB MUST réutiliser les preuves et projections applicables et signaler les données manquantes.

#### Scenario: Consulter les résultats

- **WHEN** le développeur clique sur Réactualiser
- **THEN** l’Overview présente chaque contrôle au fil de son résultat avec une coche, un avertissement ou une croix et un commentaire de trois mots au plus
- **AND** le commentaire ouvre un Overview de détail
- **AND** chaque Overview comporte un bouton OK.

#### Scenario: Identité et déclaration d’un échec

- **WHEN** la réactualisation affiche les contrôles du RUN
- **THEN** l’Overview affiche le change et la session de codage
- **AND** le bouton de déclaration CCAB apparaît seulement si un contrôle porte une croix rouge
- **AND** la déclaration au registre exige une confirmation explicite et reprend les preuves du RUN.

### Requirement: Réconciliation vérifiée d’un index de RUN clôturé

CAB MUST libérer un index ouvert d’un RUN clôturé seulement après rapprochement de ses écritures avec une livraison attestée et vérification de l’identité et de l’intégrité de l’index. CAB MUST conserver l’instantané et un reçu idempotent. Une divergence ou un effet incertain MUST bloquer cette réconciliation.

#### Scenario: Écritures présentes dans la publication

- **WHEN** CAB vérifie qu’une livraison attestée contient les écritures de l’index, y compris les déplacements vers l’archive du change
- **THEN** CAB enregistre la libération et réévalue l’archivabilité
- **AND** l’archivage reste une action distincte.
