## MODIFIED Requirements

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

#### Scenario: Preuves par chemin

- **WHEN** un worktree intégré comporte plusieurs écarts
- **THEN** CAB MUST vérifier séparément l’index, le contenu et le mode de chaque fichier concerné
- **AND** CAB MUST retirer la copie seulement lorsque les écarts sont couverts ou que leur résolution est vérifiée
- **AND** une preuve valable sur un chemin MUST rester exploitable lorsque d’autres chemins exigent une décision.

#### Scenario: Sauvegarde privée restaurable

- **WHEN** un retrait confirmé peut faire disparaître du contenu local ou des commits non fusionnés
- **THEN** CAB MUST mettre à l’abri les objets Git, l’index et le contenu local nécessaires à la restauration
- **AND** CAB MUST vérifier la reconstitution de la copie avant le retrait et conserver les preuves sur le même reçu.

#### Scenario: Retrait sans fusion

- **WHEN** l’administrateur confirme le retrait sans fusion après avoir vu les fichiers concernés
- **THEN** CAB MUST préserver la branche principale et retirer uniquement la copie et la référence confirmées, sur preuve de restauration.
- **AND** CAB MUST confirmer la disparition du dossier physique et du rattachement avant de conclure.
