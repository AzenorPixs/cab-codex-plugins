## ADDED Requirements

### Requirement: Résolution explicite d’un conflit sur une écriture expirée

CAB MUST accepter une résolution vérifiée pour un chemin expiré en conflit
dans le worktree privé. La preuve MUST couvrir l’objet de résolution, les
préimages, l’index et la branche observée.

#### Scenario: Résolution du chemin expiré

- **WHEN** la résolution est connue, le chemin est dans le périmètre de l’écriture expirée et les préimages concordent
- **THEN** CAB MUST retrouver le même objet Git et recalculer la preuve avant de réacquérir les réservations du même RUN.
- **AND** CAB MUST préserver le contenu et l’index lors de l’aperçu.

#### Scenario: Résolution non admissible

- **WHEN** le contenu est hors périmètre, l’objet Git est absent ou la preuve a divergé
- **THEN** CAB MUST maintenir la protection et préciser la divergence.
