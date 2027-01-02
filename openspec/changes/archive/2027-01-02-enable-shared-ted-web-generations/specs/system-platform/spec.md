## ADDED Requirements

### Requirement: Composition et bascule d’une génération TED Web partagée

CAB MUST construire les contributions compatibles sur une base Web attestée. Une incompatibilité de chemins, de préimages ou de dépendances MUST empêcher la composition des contributions concernées. L’effet atomique MUST comparer la génération attendue au portail actif et conserver un journal de reprise avec la base restaurable et les contributions.

#### Scenario: Deux RUNs partagent une seule bascule

- **GIVEN** les contributions de deux RUNs ont été validées pour la même base et le même consommateur Web
- **WHEN** la génération composée passe les contrôles de composition et que la base active concorde
- **THEN** CAB MUST effectuer une seule bascule atomique et attester la génération sur le consommateur actif
- **AND** le runtime installé et le schéma MUST rester identiques pendant la recette TED

#### Scenario: Une contribution échoue sur la génération commune

- **WHEN** un participant rejette sa contribution après un contrôle en échec
- **THEN** CAB MUST préserver les reçus du lot et empêcher le report depuis la génération rejetée
- **AND** la recomposition MUST omettre la contribution rejetée et exiger une nouvelle recette active pour les contributions retenues
- **AND** CAB MUST pouvoir restaurer et vérifier la dernière génération attestée si le portail devient indisponible

#### Scenario: Une interruption masque le résultat d’une bascule partagée

- **WHEN** le résultat d’une émission d’activation ou de restauration est indéterminé
- **THEN** CAB MUST conserver la protection du portail et réconcilier le journal avec la génération réellement servie
- **AND** CAB MUST retrouver le même résultat à partir de la même intention, sans réémettre un effet acquis
