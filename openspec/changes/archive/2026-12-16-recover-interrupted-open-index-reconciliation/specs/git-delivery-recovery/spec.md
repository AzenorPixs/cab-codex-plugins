## ADDED Requirements

### Requirement: Reprise de la réconciliation interrompue d’un index ouvert

Après une interruption d’une réconciliation locale d’index ouvert, CAB MUST enregistrer le succès sur preuve concordante avant d’autoriser de nouvelles écritures. La reprise MUST vérifier l’ancienne base, la nouvelle base, l’arbre candidat et sa présence dans l’index privé et le worktree, l’index ordinaire, ainsi que l’empreinte et la référence de sauvegarde. CAB MUST conserver le reçu incertain et la sauvegarde, sans rejouer les écritures Git.

#### Scenario: Effet Git déjà réalisé

- **GIVEN** la réconciliation a déplacé les références et remplacé l’index privé
- **WHEN** l’administrateur confirme l’aperçu avec son empreinte en cours de validité
- **THEN** CAB actualise les métadonnées du même RUN et du même index, consigne le reçu et exige une requalification
- **AND** une répétition de la même demande retourne le même reçu

#### Scenario: Effet incomplet ou divergent

- **WHEN** une preuve manque, une référence diverge ou des opérations concurrentes empêchent la vérification
- **THEN** CAB conserve le statut incertain et refuse la reprise
