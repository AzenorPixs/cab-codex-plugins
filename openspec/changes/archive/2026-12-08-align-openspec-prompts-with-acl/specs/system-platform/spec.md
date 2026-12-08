## MODIFIED Requirements

### Requirement: Remise à zéro d’un change pour reprise complète
CAB MUST vérifier un change archivé ou ouvert et partiellement réalisé, et faire approuver l’empreinte des effets pour le parcours historique de remise à zéro. CAB MUST refuser les accès concurrents et protéger les contributions d’autres archives hébergées par le change. Les nouvelles révisions de RCF et RCFP MUST suivre le parcours de conservation d’historique défini par le catalogue Actions.

#### Scenario: Exécution sur un change autorisé
- **WHEN** la confirmation correspond au prévol du RUN historique sous NV et que les chemins sont inchangés
- **THEN** CAB réouvre l’archive si nécessaire, décoche les tâches, retire les preuves approuvées et le rapport SGS
- **AND** le RUN peut poursuivre les douze étapes jusqu’au nouvel archivage

#### Scenario: Effet incertain ou autre activité
- **WHEN** une autre session détient le change, qu’un chemin diverge ou que l’effet est incertain
- **THEN** CAB refuse toute nouvelle remise à zéro et conserve le reçu disponible

#### Scenario: Nouveau RUN RCF ou RCFP conforme à ACL
- **WHEN** le développeur valide une reprise fondée sur une révision du prompt qui conserve l’historique
- **THEN** le parcours CAB qualifie la cible ouverte ou le successeur dans son RUN sous NV avec ses propres preuves
- **AND** la procédure ne demande aucune remise à zéro et préserve les rapports et preuves antérieurs
