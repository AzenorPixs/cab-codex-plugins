## MODIFIED Requirements

### Requirement: Livraison SCM et SCMP par DIU en root

Sauf restriction explicite du développeur, la demande d’exécution de SCM ou SCMP MUST inclure le commit et la livraison CI/CD de tous les fichiers suivis et des nouveaux fichiers non ignorés par `.gitignore`, sans sélection automatique et après validation explicite de l’inventaire initial. Ces opérations MUST utiliser
exclusivement en root `diu projects cicd <ID_PROJECT> <VERSION>`, après les
validations requises et dans les permissions techniques applicables.

#### Scenario: Session demandée et prérequis vérifiés

- **WHEN** le développeur demande une session SCM ou SCMP, le périmètre est validé et les validations, l’archivage, les rapports et le nettoyage requis sont vérifiés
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

### Requirement: Inventaire et validation avant livraison SCM
Pour une CI/CD complète autorisée, le prompt MUST présenter avant validation
les modifications suivies et tous les nouveaux fichiers non ignorés par
`.gitignore`, même non indexés, en distinguant leurs liens connus ou inconnus
avec l’objectif. La validation MUST couvrir leur inclusion intégrale,
y compris les travaux préexistants. L’inventaire MUST rester en lecture seule.

#### Scenario: Changements préexistants
- **WHEN** la livraison est prévue et des modifications préexistantes sont présentes
- **THEN** leur inventaire est présenté avant validation et leur inclusion au commit complet est explicite.

## ADDED Requirements

### Requirement: Inclusion des nouveaux fichiers non ignorés

Pour une CI/CD complète autorisée, les sept prompts de codage MUST inclure
tous les nouveaux fichiers non exclus par `.gitignore`, même non suivis ou
non indexés, sans sélection par origine, auteur, ancienneté, version ou lien
avec le change. Cette règle MUST NOT autoriser à elle seule une CI/CD dans
un prompt qui exige une demande distincte, ni étendre un commit seul à
périmètre explicite.

#### Scenario: Nouveau fichier non indexé et étranger au change
- **WHEN** un nouveau fichier non ignoré existe avant la session et ne relève pas du change
- **THEN** la CI/CD complète l’inclut après validation de l’inventaire, sans exclusion fondée sur son statut ou sa version

#### Scenario: Nouveau fichier ignoré
- **WHEN** un nouveau fichier correspond à `.gitignore`
- **THEN** l’agent respecte cette exclusion et ne force pas son ajout ; les fichiers déjà suivis restent régis par leur contrat existant

#### Scenario: Autre prompt sans demande de livraison
- **WHEN** CISM, CISMP, ISM, ISMP ou ACSP est lancé sans demande explicite de CI/CD complète
- **THEN** cette règle ne déclenche ni commit, ni tag, ni publication supplémentaire

#### Scenario: Commit seul à périmètre explicite
- **WHEN** le développeur demande uniquement un commit sur des chemins précis hors livraison complète
- **THEN** le prompt conserve ce périmètre et ne l’étend pas implicitement aux travaux préexistants

### Requirement: Absence d’exclusion supplémentaire lors de la CI/CD

Pour une CI/CD complète autorisée, le prompt MUST NOT ajouter de filtre par
fichier ou chemin, ni d’exclusion supplémentaire, même temporaire, pour
réduire le contenu livré. Il MUST NOT modifier `.gitignore`, `.git/info/exclude`,
`core.excludesFile` ou les options Git dans ce but. Une anomalie de sécurité
MUST suspendre la livraison concernée pour décision explicite, sans divulgation
de secret ni exclusion inventée.

#### Scenario: Dossier nouveau non ignoré
- **WHEN** un dossier non suivi contient des fichiers non ignorés
- **THEN** ces fichiers restent inclus ; le prompt ne crée pas d’exclusion temporaire pour les préserver hors publication

#### Scenario: Secret suspecté dans un fichier éligible
- **WHEN** un contrôle identifie une anomalie de sécurité avant livraison
- **THEN** l’agent suspend cette livraison et demande une décision sans exposer le secret ni exclure silencieusement le fichier
