## MODIFIED Requirements

### Requirement: Autorisation des fichiers du paquet actif CAB

CAB MUST borner l’édition des fichiers Python installés à une autorisation
administrative liée au RUN, à sa génération, aux chemins et aux empreintes
finales. CAB MUST contrôler l’installation de référence et les préimages
avant édition. Le témoin du portail MUST couvrir les chemins autorisés.

#### Scenario: Autorisation ou preuve divergente

- **WHEN** la correspondance, le contenu approuvé ou le consommateur actif diverge
- **THEN** CAB MUST bloquer l’écriture ou le report concerné et préserver les autres fichiers

#### Scenario: Fichier du propriétaire du projet

- **WHEN** le codeur peut lire et écrire le fichier et traverser et écrire son répertoire, et que le fichier appartient au propriétaire non privilégié du projet
- **THEN** CAB MUST utiliser ce propriétaire pour les opérations source du prévol et du report
- **AND** CAB MUST préserver le propriétaire, le mode, les réservations et les contrôles d’empreinte

#### Scenario: Droits ou identité inadmissibles

- **WHEN** la délégation exige des droits absents ou ne correspond pas au propriétaire admissible
- **THEN** CAB MUST refuser l’opération sans modifier les droits ni donner une capacité supplémentaire au codeur

#### Scenario: Reprise d’un refus de droits du prévol du paquet actif

- **WHEN** le même RUN reprend après un refus de droits, avant toute opération de codage et sans effet ou réservation en cours
- **THEN** CAB MUST conserver le refus initial et permettre un nouveau prévol sur les mêmes chemins et empreintes finales explicitement approuvés
- **AND** si le paquet a changé, CAB MUST vérifier de nouveau son manifeste et ses préimages et exiger une nouvelle autorisation administrative sur ce même périmètre
- **AND** CAB MUST refuser une empreinte, une identité ou un chemin qui diverge de l’autorisation conservée
