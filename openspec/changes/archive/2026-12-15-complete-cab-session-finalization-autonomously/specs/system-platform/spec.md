## MODIFIED Requirements

### Requirement: Réconciliation vérifiée d’un index de RUN clôturé

CAB MUST libérer un index ouvert d’un RUN clôturé seulement après rapprochement de ses écritures avec une livraison attestée ou la copie locale préservée, et après vérification de l’identité et de l’intégrité de l’index. CAB MUST conserver l’instantané et un reçu idempotent. Une divergence ou un effet incertain MUST bloquer cette réconciliation.

#### Scenario: Écritures présentes dans la publication

- **WHEN** CAB vérifie qu’une livraison attestée contient les écritures de l’index, y compris les déplacements vers l’archive du change
- **THEN** CAB enregistre la libération et réévalue l’archivabilité
- **AND** l’archivage reste une action distincte.

#### Scenario: Reprise automatique et archivage autorisé

- **WHEN** la clôture est attestée et les écritures du RUN sont vérifiables
- **THEN** CAB MUST reprendre la restitution sur le même index et en conserver le reçu, y compris après redémarrage
- **AND** CAB MUST poursuivre sur l’archivage de session si la politique l’autorise
- **AND** CAB MUST exposer l’opération en attente et son motif si une protection empêche la progression
- **AND** le LLM MUST utiliser les reçus CAB et poursuivre la reprise autorisée sans demander de confirmation intermédiaire
