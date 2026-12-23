# cab-file-permissions Specification

## Purpose
Définir les permissions de création et la compatibilité des fichiers utilisés
par CAB, tout en préservant les invariants et les accès effectifs du protocole.

## Requirements

### Requirement: Fonctionnement CAB avec permissions de groupe

CAB MUST accepter le mode 0770 pour les fichiers et répertoires qu'il utilise
et créer ses nouveaux fichiers en 0770. Il MUST accepter les autres modes
lorsque les droits POSIX et les invariants du protocole permettent l'opération.
Il MUST préserver les vérifications de type, propriété, liens et intégrité
nécessaires et MUST signaler les restrictions effectives des services tiers.

#### Scenario: État normalisé par DIU
- **WHEN** un état CAB existant est en 0770 et accessible à son processus
- **THEN** CAB poursuit l'opération sans rejeter ce seul mode

#### Scenario: Ancien état compatible
- **WHEN** un état dispose d'un autre mode et respecte les conditions POSIX et les invariants applicables
- **THEN** CAB peut poursuivre sans exiger sa normalisation

#### Scenario: Accès ou intégrité impossibles
- **WHEN** un accès effectif échoue ou un invariant de type, lien, identité ou intégrité est violé
- **THEN** CAB retourne un diagnostic et conserve les protections et les effets incertains

#### Scenario: Retour arrière d'une mise à jour
- **WHEN** une mise à jour remplace un fichier existant de mode compatible puis doit être annulée
- **THEN** le retour arrière vérifié restaure son contenu et son mode initial sans réémettre d'effet métier

### Requirement: Droits de matérialisation des worktrees de RUN

CAB MUST appliquer la politique de partage de la racine d’écriture vérifiée à chaque opération Git qui recrée des sources lors de la réconciliation d’un worktree de RUN.

#### Scenario: Avancer la base d’un worktree partagé

- **WHEN** la réconciliation recrée des chemins dans un worktree partagé avec le codeur
- **THEN** les chemins rematérialisés restent accessibles au groupe autorisé avec leur caractère exécutable Git préservé
- **AND** les droits du dépôt principal et l’umask du service restent inchangés

#### Scenario: Avancer la base d’un worktree individuel

- **WHEN** la réconciliation recrée des chemins dans un worktree réservé à son propriétaire
- **THEN** CAB conserve les droits privés du worktree
