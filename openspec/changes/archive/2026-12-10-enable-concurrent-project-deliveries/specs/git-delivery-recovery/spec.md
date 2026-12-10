## ADDED Requirements

### Requirement: Candidat intégral figé par livraison

Avant la construction d’une livraison CICDF, CAB MUST figer l’inventaire admissible, ses provenances, la base Git, la version et la révision qualifiée. CAB MUST protéger l’appropriation de la version et de son tag et vérifier les références attendues avant promotion.

#### Scenario: La branche avance après qualification
- **WHEN** une autre livraison fait avancer la tête visée
- **THEN** CAB applique la reprise Git sur le même RUN et compare le contenu à publier au candidat qualifié
- **AND** CAB exige les contrôles affectés lorsqu’un contenu qualifié change.
