## MODIFIED Requirements

### Requirement: Livraison SCM et SCMP par DIU en root

Sauf restriction explicite du développeur, la demande d’exécution de SCM ou SCMP MUST inclure le commit et la livraison CI/CD de tous les fichiers suivis et des nouveaux fichiers non ignorés par `.gitignore`, sans sélection automatique et après validation explicite de l’inventaire initial. Ces opérations MUST utiliser exclusivement en root `diu projects cicd <ID_PROJECT> <VERSION>`, après les validations et rapports requis et dans les permissions techniques applicables.

#### Scenario: Session demandée et prérequis vérifiés
- **WHEN** le développeur demande une session SCM ou SCMP, le périmètre est validé et les validations, l’archivage et les rapports requis sont vérifiés
- **THEN** l’agent direct ou l’orchestrateur lui-même en pilotage exécute la commande DIU en root avec l’identifiant du projet cible et la version incrémentée
- **AND THEN** il ne demande pas de confirmation supplémentaire si l’inventaire validé et les autres préconditions restent applicables
- **AND THEN** il n’exécute pas de cycle parallèle de commit, tag ou push par fournisseur
- **AND THEN** le commit inclut toutes les modifications suivies et tous les nouveaux fichiers non ignorés, même non indexés, préexistants ou sans rapport avec le change, après leur présentation et validation

#### Scenario: DIU crée le commit de la session
- **WHEN** DIU doit créer le commit complet des fichiers suivis et des nouveaux fichiers non ignorés de la session SCM/SCMP demandée
- **THEN** la demande d’exécution de la session couvre ce commit sans demande distincte
- **AND THEN** en pilotage, l’orchestrateur exécute lui-même la commande sans délégation à l’agent de codage

#### Scenario: Contexte root indisponible
- **WHEN** le contexte root requis n’est pas accessible
- **THEN** le prompt conserve le travail local et signale le prérequis manquant sans contourner une demande d’élévation ou de permission
- **AND THEN** il ne déclare pas la session terminée avec succès tant que le commit ou la livraison prévus restent bloqués
