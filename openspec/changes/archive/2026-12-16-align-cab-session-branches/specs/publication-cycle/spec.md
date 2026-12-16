## ADDED Requirements

### Requirement: Fusion et retrait d’un worktree avant la livraison

Pour un RUN avec worktree et change archivé, CAB MUST fusionner localement le
résultat qualifié en Publication, revenir au Nettoyage puis reprendre la
Publication sur le même RUN et le même commit. Le reçu MUST lier la révision,
l’archive, l’intégration vérifiée et les effets suivants.

#### Scenario: Fusion attestée et retrait

- **WHEN** la fusion locale est vérifiée et le worktree est éligible au retrait
- **THEN** CAB MUST revenir au Nettoyage, retirer le dossier et son enregistrement Git puis supprimer la branche locale de session
- **AND** CAB MUST reprendre la Publication depuis le commit attesté sans répéter la fusion.

#### Scenario: Protection d’un worktree

- **WHEN** l’intégration, l’identité, l’occupation ou le contenu local empêchent de prouver un retrait sûr
- **THEN** CAB MUST conserver les éléments protégés et consigner le motif dans le reçu.

#### Scenario: Reprise après interruption

- **WHEN** un passage reprend après un effet partiel ou indéterminé
- **THEN** CAB MUST réconcilier le même reçu et poursuivre uniquement les effets admissibles restant à exécuter.

#### Scenario: Parcours sans worktree

- **WHEN** le RUN est dispensé de worktree ou suit un reçu historique
- **THEN** CAB MUST conserver le parcours de publication admissible dans son profil.
