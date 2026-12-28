## MODIFIED Requirements

### Requirement: Opérations confirmées des paquets APT

CAB MUST vérifier et enregistrer le plan confirmé par l'administrateur puis observer l'état réel après l'opération. CAB MUST inclure les recommandations lors d'une installation ciblée et mémoriser les paquets liés qu'il a effectivement installés.

#### Scenario: Désinstaller une application avec des paquets liés

- **WHEN** un administrateur prépare la désinstallation du paquet principal
- **THEN** CAB propose uniquement les liens absents avant leur installation par CAB et qui ne sont plus requis ailleurs
- **AND** CAB montre les liens conservés avec leur motif et refuse tout retrait supplémentaire hors plan confirmé
- **AND** CAB conserve les données de configuration des paquets

#### Scenario: Conserver un lien partagé

- **WHEN** un paquet lié était déjà présent ou reste nécessaire à un paquet installé ou à une autre application CAB
- **THEN** CAB conserve le paquet lié et explique la décision

#### Scenario: Plan APT concurrent

- **WHEN** le plan change après confirmation
- **THEN** CAB demande une nouvelle confirmation avant mutation

#### Scenario: Réconcilier un reçu de paquets interrompu

- **WHEN** une mutation de paquets APT demeure indéterminée après sa soumission
- **THEN** CAB MUST comparer l’état dpkg stable à toutes les postconditions du plan enregistré avant la mutation, y compris les versions des dépendances et recommandations prévues
- **AND** CAB MUST conserver le même reçu et lever sa protection uniquement si toutes les postconditions sont observées, sans exécuter de nouveau le plan
- **AND** CAB MUST éviter d’attribuer à son installation les liens dont la provenance de l’effet ne peut pas être établie

#### Scenario: Conserver une protection APT en l’absence de preuve

- **WHEN** l’état attendu est absent du reçu, le relevé est indisponible, une mutation est encore en cours ou une postcondition manque
- **THEN** CAB MUST conserver l’état indéterminé et la protection du catalogue
