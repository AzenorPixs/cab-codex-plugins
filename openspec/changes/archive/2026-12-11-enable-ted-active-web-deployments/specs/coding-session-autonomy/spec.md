## MODIFIED Requirements

### Requirement: Vérification TED de la révision active

Pour un nouveau RUN TED, CAB MUST lier la preuve d’écriture à une révision
observée dans le consommateur réel de l’hôte. Le prévol MUST identifier la
cible, les chemins, la réservation et la restauration. Le reçu MUST
indiquer où et sur quelle révision l’essai fonctionnel s’est exécuté.

#### Scenario: Consommateur actif vérifié

- **WHEN** les fichiers du déploiement ont été modifiés sur l’hôte
- **THEN** CAB MUST vérifier que le consommateur actif charge cette révision et exécuter ou attester les essais sur ce consommateur
- **AND** les fichiers du projet source MUST garder leurs empreintes antérieures jusqu’au report autorisé

#### Scenario: Essai ou effet non vérifié

- **WHEN** l’essai échoue, porte sur un autre consommateur, utilise une révision périmée ou reste indéterminé
- **THEN** CAB MUST refuser le report et maintenir les protections de l’effet
- **AND** CAB MUST vérifier la restauration du déploiement et du service lorsqu’elle est admissible

#### Scenario: Déploiement Web généré admissible

- **WHEN** la cible active sert des ressources Web générées et qu’un adaptateur de l’hôte déclare leur construction isolée, leur activation et leur restauration
- **THEN** CAB MUST vérifier les droits, la version, les préimages, le consommateur et la réservation avant toute écriture
- **AND** CAB MUST admettre la cible sur le même contrat pour tout projet, session ou change autorisé
- **AND** l’atelier MUST servir à construire les ressources et la recette MUST viser le service actif

#### Scenario: Génération construite et publiée

- **WHEN** l’adaptateur construit les ressources pour une révision source qualifiée
- **THEN** CAB MUST publier atomiquement les seuls fichiers générés vérifiés avec une restauration possible
- **AND** CAB MUST vérifier la révision des ressources effectivement servies et l’identité du consommateur pendant la recette
- **AND** CAB MUST réserver le report de la source à la même révision, toujours chargée et revue

#### Scenario: Adaptateur ou effet non vérifiable

- **WHEN** la configuration de l’adaptateur, la révision active ou son état de restauration ne peut pas être vérifié
- **THEN** CAB MUST déclarer le prérequis ou l’effet précis et suspendre TED
- **AND** CAB MUST conserver les protections en cas de dérive ou d’effet indéterminé
- **AND** CAB MUST NOT proposer un repli à la place du parcours TED actif
