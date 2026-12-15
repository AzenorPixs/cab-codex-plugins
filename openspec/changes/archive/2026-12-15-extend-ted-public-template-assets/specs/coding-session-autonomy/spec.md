## ADDED Requirements

### Requirement: Extension du prévol TED d’un RUN avec un lot de modèles publics
CAB MUST permettre le renouvellement du prévol Web du même RUN après la mise à jour vérifiée de la cible, tant qu’aucune bascule ni qualification TED n’a commencé. Le renouvellement MUST vérifier l’empreinte du reçu précédent, la version, les réservations et les préimages. Les éditions antérieures MUST être reportées dans le candidat renouvelé uniquement si la préimage et les octets constatés concordent. CAB MUST refuser l’opération en cas de divergence et conserver les preuves antérieures.

#### Scenario: Renouveler le candidat après activation d’un correctif moteur
- **WHEN** la cible a été mise à jour et que le RUN présente le reçu de prévol précédent, sans effet actif ni indéterminé
- **THEN** CAB crée un candidat séparé qui contient les fichiers supplémentaires cadrés et les éditions vérifiées
- **AND** CAB ne remplace le prévol précédent qu’après vérification du candidat et de son point de restauration

#### Scenario: Attester et restaurer le lot de modèles publics
- **WHEN** le RUN qualifie un lot de modèles publics avec une révision Web et Python
- **THEN** CAB vérifie les chemins et les empreintes des modèles, puis inclut le lot dans la preuve de révision Web et de report
- **AND** le portail sert le contenu du lot via une API authentifiée
- **AND** la restauration Web restitue les modèles initiaux et le plan sans migration préserve l’empreinte PostgreSQL
