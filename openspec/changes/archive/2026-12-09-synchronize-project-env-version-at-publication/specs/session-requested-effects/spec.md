## MODIFIED Requirements

### Requirement: Versions publiques cohérentes avant Git
CAB MUST refuser une livraison CAB avant commit si les versions publiques du paquet diffèrent de la cible. CAB MUST permettre leur préparation sur les seuls fichiers réservés au RUN, conserver l'intention et exiger une nouvelle qualification des sources modifiées.

#### Scenario: Source3.9.3 et livraison3.9.4
- **WHEN** les métadonnées du paquet ne correspondent pas à3.9.4
- **THEN** le prévol refuse avant commit, tag ou envoi ; la préparation aligne uniquement les scalaires de version réservés.

#### Scenario: Réservations annoncées avant la préparation publique
- **WHEN** CAB propose une version qui implique des écritures sur les métadonnées publiques
- **THEN** la proposition MUST identifier les fichiers à réserver avant l’ouverture de l’implémentation
- **AND** la préparation MUST refuser toute réservation manquante ou expirée avant de modifier un fichier.

#### Scenario: Version déclarée lors d’une publication
- **WHEN** la Publication reçoit une version et qu’aucun NV effectif ne la conserve
- **THEN** CAB MUST réserver la configuration locale à cette étape, modifier uniquement PROJECT_VERSION après le commit local et vérifier la projection avant le premier envoi
- **AND** les mandats Git seuls conservent leurs effets Git et NV effectif conserve la configuration sans écriture.

#### Scenario: Configurations manuelle ou concurrente
- **WHEN** la version déclarée retenue à l’admission correspond déjà à la cible
- **THEN** CAB MUST attester cet alignement sans réécriture
- **AND** une divergence du fichier après admission MUST empêcher l’envoi et conserver le commit local et son reçu s’ils existent.
