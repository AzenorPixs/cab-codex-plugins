## ADDED Requirements

### Requirement: Préparation et preuve automatique du déploiement TED

Pour chaque profil TED, CAB MUST utiliser les droits autorisés, les réservations et les empreintes du RUN pour préparer les effets de son adaptateur. Les composants et la restauration de la cible MUST être vérifiables.

#### Scenario: Candidat géré par un contrôleur hôte

- **WHEN** un adaptateur demande un plan déclaratif pour le candidat TED cadré
- **THEN** CAB MUST déduire ce plan du mandat et de la révision préparée, et le contrôleur MUST vérifier la portée, les empreintes et les opérations admises.

#### Scenario: Témoins du service actif

- **WHEN** le candidat est mis en service
- **THEN** CAB MUST confirmer la révision chargée et les composants déclarés sur le consommateur réel.
- **AND** CAB MUST admettre la revue TED sur preuve technique suffisante sans rendre une action navigateur obligatoire.

#### Scenario: Reprise d’une préparation refusée avant la bascule

- **WHEN** le RUN possède un candidat préservé, aucune émission de bascule n’est observée et la même cible a été mise à jour
- **THEN** CAB MUST pouvoir préparer de nouveau le candidat après vérification de la cible, du contrôleur et des préimages dans le même RUN.
- **AND** CAB MUST conserver la trace de la préparation précédente.
