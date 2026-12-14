## MODIFIED Requirements

### Requirement: Suppression explicite d'une session CAB
CAB MUST proposer une corbeille à droite de la ligne et une prévisualisation de
suppression transactionnelle du RUN sélectionné et de ses données propres.
La confirmation irréversible et, en cas de transversalité, la confirmation des
liens partagés MUST être exigées. SID, change et import partagés MUST être
conservés. La suppression MUST refuser un effet, bail, reçu ou incident non résolu.
Les fichiers de projet MUST NOT être supprimés et un reçu minimal MUST subsister.

#### Scenario: Session partagée
- **WHEN** le RUN partage son SID, son change, son import ou ses avis avec d'autres RUN
- **THEN** la fenêtre affiche les liens et exige une confirmation supplémentaire ; toute référence de coordination encore utilisée empêche la suppression

#### Scenario: Validation fraîche et suppression
- **WHEN** une session CLOSED prouvée est confirmée sur un aperçu courant
- **THEN** CAB supprime ses enregistrements propres atomiquement, conserve les ressources partagées et restitue le même reçu après une répétition de la même requête

#### Scenario: Prévol refusé remplacé par une reprise archivée

- **WHEN** un RUN direct reste à l’étape initiale après un refus de prévol attesté et qu’un RUN ultérieur du même acteur et du même change est clos sur preuves et archivé
- **THEN** CAB MUST vérifier sous verrou que le RUN refusé ne contient aucune opération, écriture réservée, livraison, revue ni preuve d’exécution
- **AND** CAB MUST supprimer automatiquement le RUN refusé et ses données propres, sans créer d’archive de session pour lui
- **AND** CAB MUST conserver le reçu minimal de suppression, les ressources partagées et les fichiers du projet
- **AND** tout effet, réservation, reprise non archivée ou preuve divergente MUST maintenir le RUN protégé.
