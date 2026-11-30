## MODIFIED Requirements

### Requirement: Commit uniquement sur demande explicite du développeur

Hors SCM et SCMP, les prompts de codage directs et pilotés MUST NOT créer de commit sans
demande explicite du développeur, y compris via leurs sous-jobs ou outils.
Sans demande, les modifications MUST rester locales et l’absence de commit
MUST NOT bloquer la clôture ou le change suivant. Le prompt MUST NOT créer
automatiquement de tag ou de publication Git.

#### Scenario: Archivage sans demande de commit

- **WHEN** un prompt autre que SCM ou SCMP archive un change et vérifie ses rapports sans demande explicite de commit
- **THEN** le prompt conserve les modifications locales et rapporte « commit non demandé »
- **AND THEN** il ne crée automatiquement ni commit, ni tag, ni publication Git
- **AND THEN** l’invocation, la validation du périmètre, les variables Git et un accord de l’orchestrateur ne valent pas demande de commit

#### Scenario: Commit explicitement demandé

- **WHEN** le développeur demande uniquement un commit pour un périmètre défini, hors du contrat de session SCM/SCMP
- **THEN** l’agent direct ou l’orchestrateur lui-même en mode piloté réalise les contrôles applicables avant ce commit
- **AND THEN** il n’inclut pas implicitement les modifications préexistantes et ne déduit aucune autorisation de tag, push ou déploiement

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

### Requirement: Version toujours incrémentée pour une nouvelle livraison

SCM et SCMP MUST résoudre l’identifiant du projet cible depuis les sources
autorisées et vérifier la version courante et la convention d’incrément.
`<VERSION>` est un incrément de la version actuelle. Toute nouvelle livraison
MUST utiliser une version strictement supérieure.
Ils MUST NOT réutiliser la version courante, inventer une version non
vérifiable ou modifier `project.env` pour préparer les paramètres.

#### Scenario: Nouvelle version vérifiée

- **WHEN** la version courante et la convention du projet sont vérifiables
- **THEN** le paramètre VERSION respecte cette convention et est strictement supérieur à la version courante

#### Scenario: Paramètre manquant ou ambigu

- **WHEN** l’identifiant, la version courante ou la règle d’incrément n’est pas vérifiable
- **THEN** le prompt demande uniquement les informations manquantes avant toute livraison

### Requirement: Résultats et reprise vérifiables

Après DIU, le prompt MUST rapporter la version, le code de retour et les
résultats du commit, de chaque base Git et des artefacts applicables, en
distinguant succès, échec, résultat non vérifiable et non-applicabilité.
Il MUST NOT déduire la livraison du seul code de retour nul ni déclarer une
réussite avec un commit ou une livraison bloqués. Après interruption ou résultat
incertain, il MUST réconcilier l’état réel avant toute reprise sans rejeu aveugle.

#### Scenario: Livraison partiellement vérifiable

- **WHEN** DIU termine mais certains résultats ne sont pas vérifiables
- **THEN** le bilan conserve les résultats acquis et indique les incertitudes sans annoncer une livraison complète

#### Scenario: Interruption pendant DIU

- **WHEN** le résultat de la commande est incertain après une interruption
- **THEN** le prompt vérifie l’état réel avant toute reprise sans créer de doublon ni rejouer aveuglément les effets acquis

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
