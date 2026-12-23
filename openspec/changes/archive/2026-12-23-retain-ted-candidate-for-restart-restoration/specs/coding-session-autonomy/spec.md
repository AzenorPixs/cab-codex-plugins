## ADDED Requirements

### Requirement: Reprendre une restauration TED après perte de l’atelier

CAB MUST conserver sous l’identité de la génération Web les sources cadrées du candidat qui ont été qualifiées, avant toute bascule. CAB MUST lier cette copie à l’intention du point de restauration, vérifier les octets et préserver les points antérieurs.

#### Scenario: Restauration confirmée après redémarrage

- **GIVEN** la génération Web active dispose d’une copie durable de ses sources qualifiées
- **WHEN** l’atelier disparaît après redémarrage et la restauration est demandée ou en cours de confirmation
- **THEN** CAB MUST relire la copie attestée et le reçu du contrôleur sous le même identifiant
- **AND** CAB MUST confirmer un effet de restauration acquis sans le rejouer

#### Scenario: Preuves indisponibles ou divergentes

- **WHEN** le candidat manque et sa copie attestée est indisponible ou divergente, ou que le point et le reçu sont incompatibles
- **THEN** CAB MUST refuser la reprise en préservant les preuves existantes

#### Scenario: Candidat encore présent

- **WHEN** l’atelier est toujours présent
- **THEN** CAB MUST appliquer les contrôles de dérive existants sur les sources du candidat
