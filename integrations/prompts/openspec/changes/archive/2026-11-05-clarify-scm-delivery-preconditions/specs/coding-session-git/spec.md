## MODIFIED Requirements

### Requirement: Livraison SCM et SCMP par DIU en root

La demande explicite d’exécution de SCM ou SCMP MUST inclure le commit et la
livraison CI/CD de tous les fichiers versionnés du projet, sans sélection automatique et après validation explicite de l’inventaire initial. Ces opérations MUST utiliser
exclusivement en root `diu projects cicd <ID_PROJECT> <VERSION>`, après les
validations requises et dans les permissions techniques applicables.

#### Scenario: Session demandée et prérequis vérifiés

- **WHEN** le développeur demande une session SCM ou SCMP, le périmètre est validé et les validations, l’archivage, les rapports et le nettoyage requis sont vérifiés
- **THEN** l’agent direct ou l’orchestrateur lui-même en pilotage exécute la commande DIU en root avec l’identifiant du projet cible et la version incrémentée
- **AND THEN** il ne demande pas de confirmation supplémentaire pour le commit ou la livraison CI/CD inclus dans la session
- **AND THEN** il n’exécute pas de cycle parallèle de commit, tag ou push par fournisseur
- **AND THEN** le commit inclut toutes les modifications de tous les fichiers versionnés, y compris les modifications préexistantes et sans rapport avec le change traité après leur présentation et validation

#### Scenario: DIU crée le commit de la session

- **WHEN** DIU doit créer le commit de tous les fichiers versionnés de la session SCM/SCMP demandée
- **THEN** la demande d’exécution de la session couvre ce commit sans demande distincte
- **AND THEN** en pilotage, l’orchestrateur exécute lui-même la commande sans délégation à l’agent de codage

#### Scenario: Contexte root indisponible

- **WHEN** le contexte root requis n’est pas accessible
- **THEN** le prompt conserve le travail local et signale le prérequis manquant sans contourner une demande d’élévation ou de permission
- **AND THEN** il ne déclare pas la session terminée avec succès tant que le commit ou la livraison prévus restent bloqués

### Requirement: Intégralité inconditionnelle des fichiers versionnés

Le commit CI/CD MUST inclure tous les fichiers versionnés et toutes leurs
modifications sans sélection automatique, y compris les modifications préexistantes ou hors change. Le périmètre de
travail validé MUST NOT limiter le contenu de ce commit. Aucun fichier
versionné ne MUST être exclu selon son origine, son auteur, son contenu,
son statut ou sa présence dans `.gitignore`.

#### Scenario: Modifications préexistantes ou hors change

- **WHEN** des fichiers versionnés portent des modifications antérieures à la session ou sans rapport avec le change traité
- **THEN** le commit CI/CD les inclut tous après validation explicite de l’inventaire initial

#### Scenario: Fichiers versionnés également ignorés

- **WHEN** un fichier déjà versionné correspond à une règle de `.gitignore`
- **THEN** il reste inclus dans le commit avec ses modifications ; le prompt ne le retire pas de l’index pour l’exclure

#### Scenario: Suppressions et renommages

- **WHEN** des fichiers versionnés sont supprimés ou renommés, ou que des ajouts sont déjà indexés
- **THEN** le commit CI/CD inclut toutes ces opérations sans les limiter au change traité

## ADDED Requirements

### Requirement: Inventaire et validation avant livraison SCM
Lorsque la livraison SCM ou SCMP est prévue, le prompt MUST autoriser une inspection Git en lecture seule avant validation et présenter les modifications versionnées préexistantes, suppressions, renommages et ajouts indexés, en distinguant leurs liens connus ou inconnus avec l’objectif. Le commit complet et son inventaire MUST être explicitement couverts par la validation. Les fichiers non versionnés non indexés MUST être signalés distinctement sans garantir leur inclusion.

#### Scenario: Changements préexistants
- **WHEN** la livraison est prévue et des modifications préexistantes sont présentes
- **THEN** leur inventaire est présenté avant validation et leur inclusion au commit complet est explicite.

### Requirement: Réconciliation avant livraison SCM
Avant livraison, le prompt MUST rapprocher l’état courant de la base validée et des modifications prévues. Toute modification additionnelle hors périmètre ou d’origine incertaine non couverte MUST être soumise au développeur sans effacement ni exclusion automatique.

#### Scenario: Modification ultérieure non couverte
- **WHEN** une modification hors périmètre ou d’origine incertaine non couverte apparaît après validation
- **THEN** la livraison attend une décision sans effacer ni exclure automatiquement cette modification.

#### Scenario: Livraison explicitement exclue
- **WHEN** le développeur exclut la CI/CD de la session
- **THEN** le prévol de livraison ne déclenche ni commit ni publication et les autres règles Git demeurent applicables.

### Requirement: Mise à jour CI/CD de project.env
Lorsqu’une livraison SCM ou SCMP est autorisée, le workflow DIU MAY mettre à jour les valeurs du `project.env` racine du projet cible nécessaires à cette livraison, notamment `PROJECT_VERSION`, sans nouvel avis. Il MUST préserver les autres valeurs et secrets sans les exposer. Une interdiction explicite applicable à la session MUST prévaloir. L’agent MUST NOT modifier lui-même ce fichier pour préparer la commande.

#### Scenario: Version de livraison
- **WHEN** la livraison CI/CD est autorisée et son workflow nécessite de modifier la version
- **THEN** le workflow DIU peut mettre à jour `PROJECT_VERSION` sans confirmation supplémentaire.

#### Scenario: Interdiction spécifique
- **WHEN** le développeur interdit explicitement cette écriture pour la session
- **THEN** la livraison concernée est suspendue sans effectuer l’écriture.

### Requirement: Vérification des autres effets protégés
Avant la livraison le prompt MUST vérifier les effets indirects de la commande réellement appelée sur les fichiers protégés sans lire de secrets. Une écriture non autorisée ou un effet non vérifiable MUST suspendre la livraison concernée et être signalé.

#### Scenario: Effet non vérifiable
- **WHEN** les effets de la commande sur un fichier protégé ne peuvent être établis
- **THEN** la livraison est suspendue et l’incertitude est signalée.
