## ADDED Requirements

### Requirement: Constat d’une livraison interrompue avant le premier effet

CAB MUST proposer une inspection des livraisons UNKNOWN dont les étapes
restent en attente. La réconciliation MUST établir l’arrêt du worker,
l’absence d’intention d’effet et la concordance des références locales et
distantes sous verrou. Le constat MUST s’appliquer aux portées et mandats
admis, y compris Git seul avec version conservée.

#### Scenario: Worker vivant ou preuve manquante

- **WHEN** la fin du worker ou l’absence d’effet reste à établir
- **THEN** l’inspection expose le point à résoudre et CAB préserve le reçu UNKNOWN

#### Scenario: Absence d’effet prouvée

- **WHEN** une autorisation administrative confirme l’empreinte d’un constat encore valide
- **THEN** CAB conserve le reçu initial et enregistre le constat FAILED_NO_EFFECTS
- **AND** cette action ne lance aucun commit, envoi ni changement de version
