## MODIFIED Requirements

### Requirement: Reprise d’une publication Git sans tag sur commit attesté

CAB MUST proposer un aperçu d’une livraison Git sous NV interrompue après son commit et avant tout envoi attesté. Il MUST vérifier le commit, l’index, le reçu d’interruption ou la preuve de projection locale retenue, les dispenses de version ainsi que les branches et tags des forges sur le plan d’origine.

#### Scenario: Effet aval vierge sur un reçu interrompu

- **GIVEN** un commit attesté et un worker interrompu avant le premier effet distant
- **WHEN** une autorisation de reprise concorde avec l’aperçu courant
- **THEN** CAB MUST continuer sur le même RUN, le même reçu et le même commit, avec la version et les tags conservés.

#### Scenario: Divergence ou effet aval indéterminé

- **WHEN** une empreinte, une référence ou une preuve de dispense diverge, ou qu’un effet aval est indéterminé
- **THEN** CAB MUST refuser l’admission et conserver le reçu à réconcilier.

#### Scenario: Projection locale retenue avant les envois

- **GIVEN** un commit attesté et une projection locale retenue sur des réservations étrangères, avec un reçu et une preuve de nettoyage concordants
- **WHEN** les chemins redeviennent disponibles et les références locales et distantes concordent avec l’aperçu
- **THEN** CAB MUST conserver la preuve initiale et reprendre la projection, puis les envois sur le même RUN, le même reçu et le même commit
- **AND** CAB MUST revérifier les réservations et refuser toute divergence de chemin, de référence ou d’effet aval avant de poursuivre

#### Scenario: Retrait du worktree après intégration de rapports attestés

- **GIVEN** une projection synchronisée et un reçu partiel retenu avant tout envoi par le retrait du worktree
- **WHEN** les seuls écarts correspondent aux préimages des rapports attestés dans le plan de commit et aux objets enregistrés dans le commit
- **THEN** CAB MUST pouvoir terminer le retrait et poursuivre le même reçu après revérification des preuves et des forges
- **AND** CAB MUST préserver le worktree et refuser le retrait si un octet étranger à ces rapports diverge
- **AND** CAB MUST conserver les observations terminales et rattacher les effets restants à un nouveau passage corrélé au même reçu
