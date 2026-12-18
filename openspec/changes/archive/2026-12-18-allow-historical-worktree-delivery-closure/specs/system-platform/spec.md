## MODIFIED Requirements

### Requirement: Protection des preuves historiques
CAB MUST vérifier source active absente, proposal/tasks/review non vides,
tâches présentes toutes cochées et STATISTICS.md local lisible.
CAB MUST refuser maintenance, effet non terminal ou inconnu, bail détenu,
période ouverte, archive ambiguë, chemin non sûr et preuves périmées.

#### Scenario: Période ouverte ou archive incomplète
- **WHEN** une période n'est pas terminée ou une tâche est encore décochée
- **THEN** la clôture est refusée sans modifier le RUN

#### Scenario: Archive documentaire dans un worktree du dépôt

- **WHEN** un administrateur local inspecte une archive en worktree avec un reçu distinct
- **THEN** CAB MUST vérifier le rattachement du worktree détaché au commit livré, les tâches et les empreintes des fichiers attestés
- **AND** CAB MUST vérifier les qualifications et les preuves de publication et d’installation de la livraison.

### Requirement: Provenance et limites de la régularisation
Le reçu et l'audit MUST distinguer CLOSED historique d'une acceptation normale.
Tests et livraison MUST rester documentaires, sans qualification rétroactive.
CAB MUST conserver SID, RUN, génération, mandat, gel et anciens reçus ; il MUST NOT
inventer de reçu de test ou rejouer un travail. Les statistiques MUST rester
sous la responsabilité du service CAB.

#### Scenario: Ancienne exécution non démarrée
- **WHEN** un RUN archivé régularisé possède un reçu FAILED_TO_START
- **THEN** il reste inchangé et le reçu de clôture indique normal_acceptance=false

#### Scenario: Livraison réalisée par un RUN distinct

- **WHEN** la clôture documentaire est confirmée sur les preuves d’une livraison effectuée par un autre RUN
- **THEN** le reçu MUST identifier ce RUN et cette livraison et conserver le statut documentaire du RUN couvert
- **AND** CAB MUST revérifier les preuves et effectuer uniquement la clôture administrative.
