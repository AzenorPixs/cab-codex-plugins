## ADDED Requirements

### Requirement: Renouvellement à version constante d’un candidat Web restauré

CAB MUST permettre de renouveler un candidat Web TED à version constante sur le même RUN si la restauration est confirmée, le paquet et le consommateur concordent et les chemins cadrés sont toujours admissibles.

#### Scenario: Renouveler après une restauration sur la même version installée

- **WHEN** la restauration TED Web est attestée et le RUN en cours possède les réservations du déploiement
- **THEN** CAB MUST vérifier que le consommateur et les préimages correspondent à la révision restaurée
- **AND** CAB MUST préserver l’ancien reçu et les éditions vérifiées dans un candidat distinct
- **AND** CAB MUST exiger une nouvelle construction et des preuves de la nouvelle génération avant son report

#### Scenario: Protéger une restauration incomplète

- **WHEN** le reçu n’est pas confirmé, le consommateur diverge ou des effets sont indéterminés
- **THEN** CAB MUST refuser le renouvellement à version constante
