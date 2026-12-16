## MODIFIED Requirements

### Requirement: Extension du prévol TED d’un RUN avec un lot de modèles publics
CAB MUST renouveler le prévol Web du même RUN sur une cible mise à jour et vérifiée, avant bascule ou après une restauration attestée. CAB MUST vérifier le reçu, la version, les réservations et les préimages. Il MUST transférer les éditions uniquement si leur préimage et leurs octets concordent. Toute divergence MUST entraîner un refus. CAB MUST préserver les preuves antérieures.

#### Scenario: Renouveler le candidat après activation d’un correctif moteur
- **WHEN** la cible a été mise à jour et que le RUN présente le reçu de prévol précédent, sans effet actif ni indéterminé
- **THEN** CAB crée un candidat séparé qui contient les fichiers supplémentaires cadrés et les éditions vérifiées
- **AND** CAB ne remplace le prévol précédent qu’après vérification du candidat et de son point de restauration

#### Scenario: Attester et restaurer le lot de modèles publics
- **WHEN** le RUN qualifie un lot de modèles publics avec une révision Web et Python
- **THEN** CAB vérifie les chemins et les empreintes des modèles, puis inclut le lot dans la preuve de révision Web et de report
- **AND** le portail sert le contenu du lot via une API authentifiée
- **AND** la restauration Web restitue les modèles initiaux et le plan sans migration préserve l’empreinte PostgreSQL

#### Scenario: Renouveler le prévol après une restauration attestée
- **WHEN** la révision Web a été restaurée et le service installé correspond à un paquet vérifié plus récent
- **THEN** CAB MUST vérifier le reçu de restauration, les baux, les préimages et la concordance des empreintes
- **AND** CAB MUST ouvrir un nouveau candidat du même RUN et exiger de nouvelles preuves
- **AND** CAB MUST conserver les fichiers candidats ajoutés dans l’atelier sans les laisser sur le service restauré

#### Scenario: Reprendre une restauration confirmée par le contrôleur
- **WHEN** le reçu du contrôleur confirme le retour au runtime et au schéma initiaux et que CAB n’a pas encore enregistré la fin
- **THEN** CAB MUST rapprocher l’opération et son journal avant de renouveler le prévol
- **AND** CAB MUST refuser la reprise si l’effet est indéterminé ou si une empreinte diverge.
