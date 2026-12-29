## ADDED Requirements

### Requirement: Arbitrage de la bascule des candidats TED concurrents

CAB MUST ordonner les candidats prêts sur une même cible et exiger les réservations exclusives du passage avant une bascule. Ces réservations MUST couvrir le Web et le contrôleur du runtime lorsqu’il est utilisé. CAB MUST protéger l’effet jusqu’au report attesté ou à la restauration vérifiée.

#### Scenario: Deux candidats demandent la même bascule

- **WHEN** plusieurs candidats privés sont prêts pour une cible
- **THEN** CAB MUST admettre une seule bascule à la fois et exposer l’attente des autres
- **AND** CAB MUST vérifier la révision de la cible et les réservations avant l’effet

#### Scenario: L’effet de la bascule est incertain

- **WHEN** CAB ne peut pas confirmer le résultat d’une émission de bascule ou de restauration
- **THEN** CAB MUST conserver la protection de la cible et réconcilier la même opération avant d’admettre une autre bascule
