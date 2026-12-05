## ADDED Requirements

### Requirement: Remise à zéro d’un change pour reprise complète
CAB MUST vérifier un change archivé ou ouvert et partiellement réalisé, et faire approuver l’empreinte des effets. CAB MUST refuser les accès concurrents et protéger les contributions d’autres archives hébergées par le change.

#### Scenario: Exécution sur un change autorisé
- **WHEN** la confirmation correspond au prévol du RUN sous NV et que les chemins sont inchangés
- **THEN** CAB réouvre l’archive si nécessaire, décoche les tâches, retire les preuves approuvées et le rapport SGS
- **AND** le RUN peut poursuivre les douze étapes jusqu’au nouvel archivage

#### Scenario: Effet incertain ou autre activité
- **WHEN** une autre session détient le change, qu’un chemin diverge ou que l’effet est incertain
- **THEN** CAB refuse toute nouvelle remise à zéro et conserve le reçu disponible
