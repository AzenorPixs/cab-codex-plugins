## ADDED Requirements

### Requirement: Vérification des charges utiles du paquet installé après réconciliation TED

La finalisation locale CABU MUST vérifier l'empreinte Python et l'empreinte Web réellement installées contre le manifeste du paquet avant d'attester la réussite. Le paquet de réconciliation MUST provenir des sources reportées et conserver les migrations déjà appliquées. La preuve de livraison du paquet, le résultat de migration et le reçu d'installation MUST rester corrélables.

#### Scenario: Installation conforme au manifeste

- **WHEN** les contrôles du service, de version, de migration et des charges utiles installées réussissent
- **THEN** CABU atteste la génération installée et enregistre les deux empreintes vérifiées

#### Scenario: Installation partielle ou preuve de contenu divergente

- **WHEN** la version est annoncée mais une charge utile installée manque ou diverge du manifeste
- **THEN** CABU refuse de confirmer la réconciliation

#### Scenario: Migration TED à conserver

- **WHEN** la génération active reportée comprend une migration déjà appliquée
- **THEN** la réconciliation utilise un paquet portant cette migration et vérifie son maintien dans le service après installation
