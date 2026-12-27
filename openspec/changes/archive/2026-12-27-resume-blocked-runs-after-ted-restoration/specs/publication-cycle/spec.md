## ADDED Requirements

### Requirement: Reprise administrative d’un RUN clos après restauration TED

CAB MUST permettre au seul administrateur local de rouvrir le RUN direct d’origine avant publication, après une recette TED échouée, une restauration Web confirmée et une clôture bloquée attestée.

#### Scenario: Rouvrir la même identité après contrôle des preuves

- **WHEN** l’administrateur confirme l’empreinte d’un aperçu encore valide et l’autorisation du développeur
- **THEN** CAB MUST vérifier le reçu de restauration, les documents de clôture, le worktree, la recette échouée, les réservations et l’absence de publication concurrente ou engagée
- **AND** CAB MUST remettre le même RUN en état de travail, conserver son SID, son worktree et le reçu initial et exiger une nouvelle tentative d’implémentation
- **AND** le même identifiant de demande MUST restituer le même résultat

#### Scenario: Préserver les frontières d’un RUN protégé

- **WHEN** la clôture ou la restauration diverge, une livraison a été engagée, une source est gelée ou un effet demeure indécis
- **THEN** CAB MUST refuser l’opération sans modifier le RUN ni rejouer de restauration
