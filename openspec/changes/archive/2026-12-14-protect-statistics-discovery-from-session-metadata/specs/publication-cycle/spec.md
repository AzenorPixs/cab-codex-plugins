## ADDED Requirements

### Requirement: Inventaire statistique indépendant des métadonnées de session

Lors de l’inventaire statistique, CAB MUST sélectionner explicitement le chemin source, les compteurs et l’empreinte des tâches qu’il persiste sur le change. Les métadonnées destinées aux sessions MUST rester utilisables par leur projection.

#### Scenario: Inventaire de changes avec et sans lot attesté

- **WHEN** l’inventaire lit les observations de changes avec et sans code de lot
- **THEN** CAB conserve les compteurs et l’empreinte des tâches de chaque change
- **AND** la génération du rapport du change et du rapport du projet se termine
- **AND** le code de lot attesté reste disponible dans la projection Electric des sessions.

#### Scenario: Métadonnée d’observation future

- **WHEN** l’observation apporte un champ propre aux sessions en plus des données de tâches
- **THEN** le rapport statistique peut être généré avec les seuls champs attendus.
