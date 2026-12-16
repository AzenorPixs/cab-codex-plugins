## ADDED Requirements

### Requirement: Preuves de restitution dans l’alignement manuel

L’alignement manuel MUST réutiliser les contrôles de retrait de la publication
et vérifier les preuves applicables à la session, à la branche, au worktree et
aux révisions constatées.

#### Scenario: Retrait vérifié sur preuve

- **WHEN** les commits sont intégrés et le reçu permet de prouver que le contenu de la copie est couvert
- **THEN** CAB MUST vérifier la disparition du chemin et du rattachement Git avant de supprimer la référence de session sous garde de révision
- **AND** CAB MUST constater le retrait par relecture.

#### Scenario: Reprise sans répétition des effets

- **WHEN** un reçu d’alignement reprend après décision ou interruption
- **THEN** CAB MUST revalider les identités et réconcilier les effets déjà exécutés avant de poursuivre
- **AND** CAB MUST conserver la protection d’un effet encore indéterminé.
