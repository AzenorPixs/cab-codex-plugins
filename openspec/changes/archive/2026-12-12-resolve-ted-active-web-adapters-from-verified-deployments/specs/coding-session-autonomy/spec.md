## ADDED Requirements

### Requirement: Provenance vérifiable de l’adaptateur Web TED

CAB MUST privilégier un adaptateur explicitement déclaré par l’hôte. Un
adaptateur intégré lié à un paquet installé MUST être résolu à partir d’une
installation vérifiée et d’une livraison vérifiée identifiant sans ambiguïté
le projet, la version et l’empreinte du même paquet. CAB MUST appliquer
cette règle quel que soit le déclenchement autorisé de l’installation,
et conserver les contrôles de la cible active et de la restauration.

#### Scenario: Installation vérifiée par un parcours autorisé

- **GIVEN** le paquet de la version active est installé avec une empreinte vérifiée
- **AND** une livraison vérifiée de ce même paquet identifie un seul projet
- **WHEN** le projet correspondant demande un prévol TED
- **THEN** CAB MUST résoudre son adaptateur intégré et vérifier le déploiement actif

#### Scenario: Rattachement insuffisant ou divergent

- **WHEN** l’installation ne peut pas être vérifiée ou la preuve de livraison est absente, étrangère ou ambiguë
- **THEN** CAB MUST indiquer le prérequis précis qui manque ou diverge et suspendre TED avant toute écriture
