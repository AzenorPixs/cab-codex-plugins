## MODIFIED Requirements

### Requirement: Fusion et retrait d’un worktree avant la livraison

Pour un RUN avec worktree de codage et change archivé, ainsi que pour un nouveau candidat de publication intégrale CICDF ou GITF, CAB MUST fusionner localement le résultat qualifié en Publication après un premier passage au Nettoyage, revenir au Nettoyage puis reprendre la Publication sur le même RUN, le même reçu et le même commit. Le reçu MUST lier la révision, l’archive applicable, l’intégration vérifiée et les effets suivants.

#### Scenario: Fusion attestée et retrait

- **WHEN** la fusion locale est vérifiée et le worktree est éligible au retrait
- **THEN** CAB MUST revenir au Nettoyage, retirer le dossier et son enregistrement Git puis supprimer la branche locale de session ou les références temporaires propres au worktree de publication
- **AND** CAB MUST vérifier l’absence de ces ressources avant de reprendre la Publication depuis le commit attesté sans répéter la fusion.

#### Scenario: Protection d’un worktree

- **WHEN** l’intégration, l’identité, l’occupation ou le contenu local empêchent de prouver un retrait sûr
- **THEN** CAB MUST conserver les éléments protégés et consigner le motif dans le reçu.

#### Scenario: Reprise après interruption

- **WHEN** un passage reprend après un effet partiel ou indéterminé
- **THEN** CAB MUST réconcilier le même reçu et poursuivre uniquement les effets admissibles restant à exécuter.

#### Scenario: Parcours sans worktree

- **WHEN** un RUN hors publication intégrale est dispensé de worktree ou qu’un RUN suit un reçu historique
- **THEN** CAB MUST conserver le parcours de publication admissible dans son profil.

#### Scenario: Nettoyage avant les effets externes d’une publication intégrale

- **WHEN** le premier passage en Publication a attesté la fusion locale du candidat intégral
- **THEN** CAB MUST attendre la vérification du retrait complet de son worktree avant tout envoi Git ou toute fabrication ou publication d’artefact de ce candidat
- **AND** CAB MUST reprendre les effets autorisés depuis le commit attesté sur le même reçu.
