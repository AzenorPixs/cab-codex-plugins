## MODIFIED Requirements

### Requirement: Arbitrage de la bascule des candidats TED concurrents

CAB MUST ordonner les candidats prêts sur une même cible et exiger les réservations exclusives du passage avant une bascule. Ces réservations MUST couvrir le Web et le contrôleur du runtime lorsqu’il est utilisé. CAB MUST protéger l’effet jusqu’au report attesté ou à la restauration vérifiée.

#### Scenario: Deux candidats demandent la même bascule

- **WHEN** plusieurs candidats privés sont prêts pour une cible
- **THEN** CAB MUST admettre une seule bascule à la fois et exposer l’attente des autres
- **AND** CAB MUST vérifier la révision de la cible et les réservations avant l’effet

#### Scenario: L’effet de la bascule est incertain

- **WHEN** CAB ne peut pas confirmer le résultat d’une émission de bascule ou de restauration
- **THEN** CAB MUST conserver la protection de la cible et réconcilier la même opération avant d’admettre une autre bascule

#### Scenario: Requalifier un candidat sur une nouvelle base

- **WHEN** la base a évolué avant la bascule d’un candidat privé
- **THEN** CAB MUST continuer de vérifier les modules de production installés et les fichiers cadrés, indépendamment des différences de modules de test non cadrés
- **AND** CAB MUST réconcilier une modification de préimage seulement si les trois copies ont été vérifiées et que leur fusion est sans conflit
- **AND** CAB MUST préserver le candidat en cas d’écart ou de conflit et réutiliser le même RUN
- **AND** CAB MUST conserver les preuves du candidat précédent et demander une nouvelle qualification du candidat rapproché avant bascule

#### Scenario: Clôturer une sonde au refus d’exclusivité attendu

- **GIVEN** un RUN direct cadré pour vérifier le refus de prévol TED exclusif se termine à l’étape de prévol avec le refus attendu attesté
- **WHEN** son propriétaire natif demande explicitement une clôture sur preuve
- **THEN** CAB MUST vérifier le reçu d’origine, l’identité du RUN et l’absence de change source, de réservation et d’effet métier
- **AND** CAB MUST enregistrer un reçu terminal typé sur le même RUN, préserver l’événement de prévol et laisser la sonde sans rejeu
- **AND** CAB MUST retourner le même reçu à demande identique et refuser un motif différent, une preuve périmée ou un effet non réconcilié
