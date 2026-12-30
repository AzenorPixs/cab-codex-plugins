## ADDED Requirements

### Requirement: Clôture d’un RUN de développement sur preuve d’une reprise livrée

CAB MUST permettre à l’administrateur local de prévisualiser puis de clore un RUN de développement bloqué lorsqu’une reprise du même change est liée, livrée et clôturée dans la même session. CAB MUST conserver le contrat de développement et le reçu de blocage.

#### Scenario: Clore sur une preuve de reprise admissible

- **WHEN** la reprise couvre les chemins et les critères initiaux, le change est archivé et aucun effet ni réservation ne protège le RUN initial
- **THEN** CAB enregistre un reçu CLOSED qui cite la clôture de la reprise, sa livraison et le reçu de blocage initial
- **AND** CAB ne rejoue aucune opération, livraison ni activation

#### Scenario: Refuser une preuve divergente

- **WHEN** le périmètre, l’identité, la qualification, le reçu ou l’état des effets diverge de l’aperçu
- **THEN** CAB conserve le RUN initial en BLOCKED et expose le motif

#### Scenario: Reprendre une demande après réponse perdue

- **WHEN** la même demande autorisée est présentée de nouveau avec le même identifiant
- **THEN** CAB restitue le même reçu et refuse toute autre intention sous cet identifiant
