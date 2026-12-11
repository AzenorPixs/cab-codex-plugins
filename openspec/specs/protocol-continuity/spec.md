# protocol-continuity Specification

## Purpose

Préserver les échanges, décisions et observations CAB pendant une interruption de transport ou une bascule compatible, tout en conservant les identités, acquittements et protections des effets métier.

## Requirements

### Requirement: État de communication durable et corrélé

CAB MUST conserver durablement les validations admises, décisions enregistrées,
acquittements et identités d’opération nécessaires à une reprise. La lecture
MUST vérifier schéma, propriétaire, chemin, RUN, contexte et concordance avec
le registre métier avant tout usage exécutable. Une décision absente ou une
réponse native incertaine MUST NOT devenir une approbation ou une permission.

#### Scenario: Reprise d’une validation admise
- **WHEN** le contrôleur redémarre après l’admission durable d’une demande
- **THEN** la même identité et sa décision durable sont retrouvées sans nouvelle demande ni effet dupliqué

#### Scenario: Permission en issue inconnue
- **WHEN** la transmission native a pu réussir sans acquittement durable
- **THEN** la reprise conserve les protections et exige une preuve native avant toute continuation

### Requirement: Observation durable avec curseur

Les observations publiques MUST rester filtrées, bornées et non autorisantes.
Leur identité et séquence MUST survivre à un redémarrage. Une reprise par
curseur MUST distinguer rattrapage complet, doublon et lacune ; une observation
MUST NOT prouver à elle seule la décision ou la fin d’un effet.

#### Scenario: Reconnexion après bascule
- **WHEN** un client reprend depuis son dernier curseur conservé
- **THEN** les nouvelles observations sont restituées dans l’ordre et une fenêtre dépassée est signalée explicitement

### Requirement: Transfert contrôlé distinct du crash

Un transfert compatible MAY conserver la validité des baux et accès sains
uniquement après un reçu durable concordant, une frontière sans transmission
native critique en cours et la reprise de l’autorité unique. Les ressources
déjà incertaines MUST rester protégées. Le transfert MUST NOT attendre la fin
des commandes natives longues. Un crash ou reçu absent, consommé, périmé ou
divergent MUST conserver les protections de restauration historiques.

#### Scenario: Commande longue pendant maintenance compatible
- **WHEN** une commande déjà autorisée s’exécute pendant une bascule certifiée
- **THEN** son identité et ses ressources sont conservées sans nouveau once et les accès sains ne demandent pas une réconciliation générale

#### Scenario: Ancien lecteur sans contrat de transfert
- **WHEN** la source active est 2.1.81 et ne produit pas ce reçu
- **THEN** la transition ne revendique pas une continuité certifiée et conserve les voies de récupération historiques

### Requirement: Interruption de transport distincte de l’issue métier

Une déconnexion SSE ou HTTP MUST être observable sans transformer à elle seule
toutes les opérations en effets inconnus. Les effets et ressources MUST rester
protégés jusqu’à leur résultat corrélé. Les échanges techniques réessayés MUST
être dédupliqués par identité ; une permission once MUST NOT être réémise sur
la seule base d’une coupure ou d’un délai.

#### Scenario: SSE interrompu pendant une exécution
- **WHEN** le SSE disparaît alors qu’une opération native est en cours
- **THEN** CAB conserve son état durable, annonce le transport interrompu et réconcilie le résultat corrélé après reconnexion

### Requirement: Retrouver un reçu après perte de réponse MCP

Le broker MUST permettre de retrouver une demande existante par les identités
exactes requestId, RUN, session, opération et empreinte. Cette consultation
MUST NOT créer une demande, notifier le contrôleur ou autoriser un effet.
Une absence ou portée divergente MUST retourner une absence sans révéler la
demande étrangère. Le reçu retrouvé MUST conserver son approval_id d’origine.

#### Scenario: Réponse initiale perdue pendant CABU
- **WHEN** la demande est persistée mais son approval_id n’a pas atteint le codeur
- **THEN** la consultation corrélée retrouve ce même reçu et permet son polling sans nouvelle demande ni once

### Requirement: Interruption technique distincte d’un refus avant admission

Un HTTP 503 transport-update-in-progress MUST garder une demande PENDING.
Un délai de retry filtré et borné MAY accélérer la notification de la même
demande, sous sa lease exacte et avec un budget de reprises rapides. Les
autres erreurs MUST garder leur backoff existant. Ce retry MUST NOT créer
une décision, permission ou nouvelle demande.

#### Scenario: Bascule courte et même notification
- **WHEN** le contrôleur signale une interruption de transport reconnue
- **THEN** le broker reprogramme la même notification sous un délai borné sans la classer NOT_ADMITTED

### Requirement: Readiness reprise d'un broker réellement préservé

Une bascule certifiée MAY conserver une readiness READY récente si le PID,
le démarrage système et la connexion MCP du même broker sont vérifiés.
L'instance, version et date d'observation MUST rester inchangées ; ce reçu
MUST NOT inventer une publication fraîche. Une identité absente, divergente,
un âge supérieur à trente-cinq secondes ou un défaut MCP MUST imposer une
nouvelle publication native, sans annuler un transfert métier valide.

#### Scenario: Contrôleur remplacé et broker inchangé
- **WHEN** le broker d'avant bascule est encore le même processus connecté et sa readiness reste dans la fenêtre de fraîcheur
- **THEN** les échanges reprennent sans attendre le prochain heartbeat et sans rajeunir cette mesure

### Requirement: Consultation native pendant un prévol

Un lookup_validation natif qualifié MAY être classé comme observation sans
effet dans un prévol. Son enveloppe et sa corrélation MUST être vérifiées.
Son résultat, notamment found=false, MUST NOT remplacer la preuve exigée
d'un refus, de NO_EFFECT ou de l'absence d'une permission consommée.

#### Scenario: Reçu consulté après réponse perdue
- **WHEN** un wrapper natif non exécuté et corrélé retourne le snapshot du reçu
- **THEN** cette lecture ne constitue pas un effet environnemental et conserve toutes les preuves métier du prévol

### Requirement: Parcours d’un projet

Le protocole distribué CAB MUST définir le parcours à l’échelle du projet et
les preuves des onze états `intention`, `framing`, `framing_complete`,
`specifying`, `specification_complete`, `changes_declared`, `in_development`,
`released`, `operational`, `decommissioning` et `retired`. CAB MUST
NOT assimiler un état de change ou de session seul à un état du projet.

#### Scenario: Préparation de la réalisation

- **GIVEN** un référentiel couvrant le cadrage validé
- **WHEN** les changes déclarés couvrent le périmètre de la première réalisation et que l’implémentation reste à démarrer
- **THEN** le projet est à l’état `changes_declared`.

### Requirement: Détermination conjointe de l’état initial

CAB MUST évaluer un projet READY à sa déclaration et lors de ses recalculs
pertinents. CAB MUST initialiser automatiquement PROJECT_STATE si la clé est
absente et qu’un seul état est corroboré sans valeur par défaut. CAB MUST
vérifier la fraîcheur des preuves, écrire sur la révision du fichier observé,
préserver le contenu existant, confirmer l’écriture, synchroniser la
projection et journaliser l’état avec la révision des observations.

#### Scenario: Projet enregistré avec un seul état corroboré

- **GIVEN** un projet READY, une clé absente et un unique état corroboré par les preuves actuelles
- **WHEN** la réconciliation CAB recalcule ce projet
- **THEN** CAB ajoute la déclaration au fichier source sur sa révision observée, journalise et synchronise la valeur vérifiée
- **AND** un recalcul sur les mêmes preuves conserve la valeur sans réémettre l’initialisation.

#### Scenario: Nouveau projet READY

- **GIVEN** un projet fraîchement déclaré
- **WHEN** le projet est READY et son fichier lisible
- **THEN** CAB évalue l’état initial
- **AND** si les preuves sont insuffisantes, CAB le réévalue au prochain recalcul pertinent.

#### Scenario: Proposition corroborée

- **GIVEN** une clé absente et une proposition motivée concordant avec les observations CAB
- **WHEN** le LLM soumet la décision motivée pour cette révision, y compris si plusieurs candidats sont corroborés
- **THEN** CAB ajoute la déclaration au fichier source et synchronise la valeur vérifiée.

#### Scenario: Absence d’accord ou source modifiée

- **WHEN** la source est indisponible, les preuves sont insuffisantes ou ambiguës, une affectation valide, invalide ou dupliquée est présente, ou la révision a changé
- **THEN** CAB préserve la source et rend le motif consultable, en laissant l’état indéterminé lorsque la clé était absente
- **AND** après un changement de révision, toute nouvelle tentative repose sur une nouvelle lecture du fichier et une réévaluation des preuves.

### Requirement: Frontière initiale entre livraison et exploitation du projet

Une publication de paquet ou d’image vérifiée avec des changes ouverts MUST
permettre le calcul de `released`. Avec zéro change ouvert observé, elle MUST
permettre le calcul de `operational`. CAB MUST conserver séparément la preuve
éventuelle de l’usage effectif. Un jalon déjà atteint MUST NOT régresser
automatiquement.

#### Scenario: Projet en exploitation et évolution ultérieure
- **GIVEN** une publication vérifiée et zéro change ouvert
- **WHEN** la dernière archive est constatée puis un change est rouvert
- **THEN** CAB calcule `operational` et maintient ce jalon lors de la réouverture.

### Requirement: Réévaluation de l’état déclaré d’un projet

CAB MUST restituer l’état déclaré et les observations révisées avec les
candidats corroborés même quand la clé existe. Le LLM MUST confronter les
faits à l’échelle du projet et motiver l’état proposé. L’observation et le
diagnostic MUST rester en lecture seule.

#### Scenario: Jalon déclaré et preuves nouvelles
- **GIVEN** un état déclaré et des preuves observables liées au projet
- **WHEN** la réévaluation est demandée
- **THEN** CAB restitue l’état déclaré, les candidats et la révision de leurs observations.
- **AND** le LLM explique un écart ou confirme le jalon.

### Requirement: Autorisation et enregistrement d’une transition d’état

CAB MUST exiger une autorisation d’écriture tracée qui lie projet, codeur,
états de départ et d’arrivée et révision des observations. CAB MUST refuser
une valeur identique, une source ambiguë, une preuve non corroborée ou une
dérive. Il MUST vérifier puis remplacer uniquement l’affectation existante
et resynchroniser sa projection depuis `project.env`.

#### Scenario: Transition autorisée et corroborée
- **GIVEN** un état déclaré, un candidat motivé et une autorisation enregistrée pour cette révision
- **WHEN** le codeur autorisé soumet la transition
- **THEN** CAB contrôle de nouveau les preuves, écrit conditionnellement la valeur et restitue un reçu sur la projection confirmée.

#### Scenario: Concurrence et reprise du même reçu
- **WHEN** la source ou les observations changent avant l’écriture
- **THEN** CAB MUST refuser l’écriture et permettre une nouvelle observation.
- **AND** le même identifiant MUST restituer la transition déjà constatée sans réécrire le fichier.

### Requirement: Calcul non régressif du parcours du projet

CAB MUST distinguer faits déterministes et maturité documentaire. Sans
publication, des changes déclarés et aucune réalisation prouvée donnent
`changes_declared`. Une preuve de réalisation ou une archive donne
`in_development`. Sans change actif ni archive, le LLM motive la maturité du
référentiel ou du cadrage. L’intention suppose zéro cadrage exploitable.

#### Scenario: Projet réalisé en attente de première publication
- **GIVEN** une archive, zéro change ouvert et aucune publication vérifiée
- **THEN** CAB retient `in_development` si la couverture des observations permet cette conclusion.

#### Scenario: Modification manuelle concurrente ou souveraine
- **WHEN** le développeur change la valeur dans `project.env`
- **THEN** CAB projette cette valeur, rejette les écritures fondées sur l’ancienne révision et ne réapplique pas automatiquement les mêmes faits pour l’écraser.
- **AND** un examen des jalons inférieurs requiert une demande explicite.
