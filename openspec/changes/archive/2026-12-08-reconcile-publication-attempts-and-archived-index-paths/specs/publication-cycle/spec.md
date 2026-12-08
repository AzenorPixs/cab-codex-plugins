## ADDED Requirements

### Requirement: Réconciliation des tentatives de Publication

CAB MUST annuler une tentative de Publication remplacée avant livraison et son Changelog encore ouvert. Chaque opération de livraison MUST être rattachée à la référence de passage du reçu. CAB MUST refuser la réconciliation lorsque les preuves divergent.

#### Scenario: Nouveau passage après un Changelog en attente
- **WHEN** une tentative encore en attente du Changelog est remplacée sans effet de livraison
- **THEN** CAB MUST fermer le passage et son Changelog avec l’état Annulé et ouvrir une tentative distincte.
- **AND** les opérations de la nouvelle livraison MUST apparaître sous cette nouvelle tentative.

#### Scenario: Divergence historique sur un RUN clôturé
- **WHEN** un administrateur autorisé confirme un aperçu lié à un reçu de livraison terminé
- **THEN** CAB MUST corriger les liens de chronologie établis par les preuves et préserver la clôture, la livraison et les reçus.

### Requirement: Chemins d’index déplacés vers une archive

CAB MUST utiliser la relocalisation vérifiée du change pour distinguer un ancien chemin indexé d’une modification admissible. L’indexation de session MUST être corrigée uniquement à Publication. Les empreintes doivent concorder et les chemins étrangers restent protégés.

#### Scenario: Nouveau fichier indexé sous son ancien chemin
- **WHEN** le fichier d’origine est absent, l’archive est corroborée et les deux contenus concordent
- **THEN** CAB MUST permettre de retirer l’entrée obsolète de l’index isolé et conserver le fichier archivé.
- **AND** CICDF MUST exclure l’ancien chemin indexé de sa capture des autres sessions.
