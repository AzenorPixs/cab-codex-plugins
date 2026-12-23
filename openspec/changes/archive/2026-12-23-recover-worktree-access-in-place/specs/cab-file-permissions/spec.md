## ADDED Requirements

### Requirement: Droits de matérialisation des worktrees de RUN

CAB MUST appliquer la politique de partage de la racine d’écriture vérifiée à chaque opération Git qui recrée des sources lors de la réconciliation d’un worktree de RUN.

#### Scenario: Avancer la base d’un worktree partagé

- **WHEN** la réconciliation recrée des chemins dans un worktree partagé avec le codeur
- **THEN** les chemins rematérialisés restent accessibles au groupe autorisé avec leur caractère exécutable Git préservé
- **AND** les droits du dépôt principal et l’umask du service restent inchangés

#### Scenario: Avancer la base d’un worktree individuel

- **WHEN** la réconciliation recrée des chemins dans un worktree réservé à son propriétaire
- **THEN** CAB conserve les droits privés du worktree
