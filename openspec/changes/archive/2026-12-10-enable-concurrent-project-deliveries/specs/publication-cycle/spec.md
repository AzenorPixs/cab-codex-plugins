## ADDED Requirements

### Requirement: Exécution concurrente des livraisons d’un projet

CAB MUST permettre plusieurs livraisons CICDF d’un même projet à partir de candidats qualifiés et d’artefacts isolés. CAB MUST protéger toute écriture partagée de la livraison et de la Fabrique par une réservation durable identifiant la ressource et l’intention. L’état indéterminé MUST préserver les reçus et les réservations des effets exposés jusqu’à réconciliation sur preuves.

#### Scenario: Travaux et attente ciblée
- **WHEN** deux livraisons du même projet disposent de candidats qualifiés
- **THEN** leurs constructions isolées peuvent avancer simultanément
- **AND** CAB suspend une écriture en conflit en indiquant la ressource et le reçu bloqueur.

#### Scenario: Réponse perdue sur un effet externe
- **WHEN** le résultat d’une écriture partagée est indéterminé après dispatch
- **THEN** CAB conserve la protection au redémarrage et n’autorise la reprise que sur preuve et selon les préconditions du reçu.

#### Scenario: Reçu antérieur à la migration
- **WHEN** les informations d’un reçu historique ne permettent pas de borner un effet encore protégé
- **THEN** CAB maintient une protection conservatoire par projet jusqu’à réconciliation.

### Requirement: Promotion ordonnée des artefacts

CAB MUST lier chaque artefact à la version et à la révision qualifiée de la livraison. CAB MUST sérialiser la promotion des pointeurs et la rétention par dépôt d’artefacts, y compris pour la Fabrique.

#### Scenario: Une ancienne construction s’achève tardivement
- **WHEN** une version plus récente a déjà été promue
- **THEN** CAB préserve les preuves de l’ancienne construction et maintient le pointeur sur la version promue.
