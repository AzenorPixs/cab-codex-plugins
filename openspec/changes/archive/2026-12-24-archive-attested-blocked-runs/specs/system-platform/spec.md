## MODIFIED Requirements

### Requirement: Clôture bloquée dans un worktree privé

CAB MUST résoudre le bilan de blocage et le rapport statistique du change à partir du worktree privé vérifié du RUN lorsque ce worktree reste sa source d’écriture. Les protections de chemin MUST s’appliquer aux chemins relatifs à cette racine et les réservations MUST rester rattachées au projet.

#### Scenario: Fermer un RUN qui possède un worktree privé

- **WHEN** la clôture bloquée est autorisée après réconciliation des effets et restitution des ressources du RUN
- **THEN** CAB produit BLOCKERS.md et STATISTICS.md dans le seul change actif du worktree propriétaire
- **AND** CAB atteste l’identité de cette racine ainsi que les chemins relatifs et empreintes des deux rapports avant de déclarer le RUN BLOCKED
- **AND** CAB préserve le dépôt canonique et les autres worktrees

#### Scenario: Vérifier un reçu de blocage

- **WHEN** le même responsable relit le reçu de clôture avec le même identifiant et la même intention
- **THEN** CAB renvoie le reçu d’origine
- **AND** une intention divergente ou une écriture encore incertaine ne déclenche aucun nouveau rapport

#### Scenario: Archiver un RUN dont le blocage est attesté

- **WHEN** le propriétaire ou une autorité CAB demande explicitement l’archivage d’un RUN BLOCKED
- **THEN** CAB MUST vérifier le reçu terminal, ses rapports et leurs empreintes, ainsi que l’absence de bail, d’index ouvert ou d’effet indéterminé
- **AND** CAB MUST archiver sa session en conservant le statut BLOCKED, la progression, les reçus, les index et les sources du RUN
- **AND** CAB MUST refuser un aperçu périmé et retrouver le reçu lors d’une demande identique.
