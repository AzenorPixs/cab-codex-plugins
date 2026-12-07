## ADDED Requirements

### Requirement: Rattachement attesté d’une signature de publication GitHub historique

CAB MUST permettre un rattachement administratif ciblé d’anciens reçus
vérifiés à un dépôt GitHub identifié. Il MUST vérifier l’identité du dépôt,
la signature commune, au moins deux ancrages de publication et les références
historiques des livraisons concernées. Il MUST conserver un reçu de preuve
distinct et intégrer exactement les identités attestées au compteur.

#### Scenario: Release conservée et paquet historique retiré
- **GIVEN** un reçu de paquet vérifié, deux ancrages concordants de la même signature et une release historique dont l’objet de tag d’origine est démontré
- **WHEN** l’administrateur demande le rattachement au dépôt vérifié
- **THEN** CAB enregistre l’association, conserve les reçus d’origine et compte la publication une seule fois.

#### Scenario: Identité insuffisante ou requête relue
- **WHEN** un ancrage, une signature, une référence ou le dépôt divergent
- **THEN** CAB MUST refuser l’écriture.
- **AND** un même identifiant MUST restituer son reçu enregistré si les paramètres sont identiques.
