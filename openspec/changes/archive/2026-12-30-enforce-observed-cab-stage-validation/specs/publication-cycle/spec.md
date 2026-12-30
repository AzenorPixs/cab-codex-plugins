## MODIFIED Requirements

### Requirement: Validation intégrale avant archivage final d’une session CAB

La clôture et l’archivage final d’une session CAB régie par un cycle de douze étapes MUST exiger une ouverture et une validation attestées pour chacune des douze étapes. Le mandat CAB MUST imposer cette obligation à tous les parcours de ce cycle.

#### Scenario: Valider un passage sans action

- **WHEN** le profil ou la reprise dispense une étape d’effet
- **THEN** CAB effectue le contrôle, enregistre son ouverture et sa validation sur la même tentative, puis indique le motif de dispense sur le passage terminé

#### Scenario: Protéger l’archivage final

- **WHEN** une étape ne dispose pas d’une validation sur sa tentative courante
- **THEN** CAB refuse la clôture ou le nouvel archivage final et indique les étapes manquantes
- **AND** l’archivage OpenSpec reste exécuté à l’étape 9 selon ses propres critères

## ADDED Requirements

### Requirement: Présentation d’un passage effectué sans effet

CAB MUST distinguer un passage effectué et validé sans effet d’un passage non effectué. Le détail MUST exposer la provenance de la validation, ainsi que les mesures de tokens attestées ou leur absence.

#### Scenario: Valider une reprise sans effet

- **WHEN** CAB vérifie une étape sur la preuve d’une reprise livrée
- **THEN** CAB affiche le passage terminé avec le reçu réutilisé
- **AND** CAB ne crée aucun compteur de tokens sans preuve native

#### Scenario: Corriger un passage historique validé

- **WHEN** les reçus concordants prouvent qu’un passage historique signalé comme non exécuté a été ouvert et validé
- **THEN** CAB corrige son état sur preuve, en conservant ses horodatages, les reçus et l’ancien état dans l’audit
