## ADDED Requirements

### Requirement: Reprise d’une publication Git sans tag sur commit attesté

CAB MUST proposer un aperçu d’une livraison Git sous NV interrompue après son commit et avant tout envoi attesté. Il MUST vérifier le commit, l’index, le reçu d’interruption, les dispenses de version ainsi que les branches et tags des forges sur le plan d’origine.

#### Scenario: Effet aval vierge sur un reçu interrompu

- **GIVEN** un commit attesté et un worker interrompu avant le premier effet distant
- **WHEN** une autorisation de reprise concorde avec l’aperçu courant
- **THEN** CAB MUST continuer sur le même RUN, le même reçu et le même commit, avec la version et les tags conservés.

#### Scenario: Divergence ou effet aval indéterminé

- **WHEN** une empreinte, une référence ou une preuve de dispense diverge, ou qu’un effet aval est indéterminé
- **THEN** CAB MUST refuser l’admission et conserver le reçu à réconcilier.
