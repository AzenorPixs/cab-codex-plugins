## ADDED Requirements

### Requirement: Réconciliation d’une indexation statistique devenue obsolète

CAB MUST permettre à un administrateur local de prévisualiser et réconcilier un verrou détenu par un ancien travail d’indexation globale arrêté et incertain lorsqu’une livraison ultérieure liée au RUN de clôture atteste le contenu courant.

#### Scenario: Livraison postérieure attestée et rapports concordants

- **GIVEN** la clôture validée attend le verrou d’un job `UNKNOWN` arrêté, dont le travail incertain est limité à l’indexation globale
- **AND** la livraison ultérieure du même RUN est complète et attestée
- **WHEN** les rapports global et archivé concordent dans le dossier, l’index partagé, HEAD et le commit livré
- **THEN** l’aperçu restitue une empreinte et les preuves observées sans effet
- **AND** la décision administrative relit les preuves sous les verrous CAB et Git, consigne le reçu incertain et libère ce seul verrou
- **AND** la clôture statistique peut reprendre en conservant la livraison et les effets distants acquis

#### Scenario: Preuve insuffisante ou intention divergente

- **WHEN** un écrivain vit, les rapports divergent, la livraison postérieure manque, l’aperçu est périmé ou la demande stable désigne une autre intention
- **THEN** CAB refuse la décision et préserve le verrou et les reçus
- **AND** une demande identique déjà admise restitue le même reçu de réconciliation
