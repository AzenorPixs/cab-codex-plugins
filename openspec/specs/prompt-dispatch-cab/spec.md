# prompt-dispatch-cab Specification

## Purpose

Résoudre les prompts du projet courant depuis le catalogue versionné de CAB et distribuer le point d’entrée PROMPT avec le protocole CAB.

## Requirements

### Requirement: Résolution authentifiée du catalogue CAB

CAB MUST résoudre le projet courant par le périmètre d’accès existant ou par la consultation depuis un chat Codex autorisé. Pour DOP, CAB MUST vérifier le contexte natif. La résolution MUST NOT lire DEVOPS.md pour localiser un prompt, écrire dans le catalogue ni ouvrir un RUN. LIST MUST retourner les métadonnées sans Markdown. Un code MUST retourner la révision active, son mode, sa version, son empreinte SHA-256, son Markdown et ses métadonnées d’exécution, ou une erreur explicite.

#### Scenario: Consulter depuis un projet autorisé sans rubrique Prompts

- **WHEN** la racine d’un projet autorisé est transmise avec LIST ou un code actif
- **THEN** le catalogue CAB répond indépendamment du contenu de DEVOPS.md du projet
- **AND** LIST n’affiche pas les corps Markdown et aucune consultation ne crée un RUN

#### Scenario: Action non disponible

- **WHEN** le projet est hors périmètre ou le code désigne un prompt absent, inactif ou supprimé
- **THEN** CAB refuse la résolution sans chercher une autre source

### Requirement: Consultation depuis un chat Codex autorisé

La résolution d’un prompt du catalogue standard et la lecture MCP des métadonnées MUST être possibles sans rattachement ni grant lorsque le profil Codex est actif et authentifié, que le projet est enregistré et `READY`, et que le chat natif correspond à la racine canonique du projet. Dans cette voie, le MCP MUST identifier le chat par le contexte natif de l’appel. CAB MUST NOT déduire la racine du chat des paramètres de la requête.

#### Scenario: Consulter depuis un nouveau chat

- **WHEN** un profil Codex actif et authentifié ouvre un chat à la racine canonique d’un projet historique ou nouvellement créé en état `READY`
- **THEN** un prompt actif se résout en mode direct ou piloté avec son texte, sa version, son SHA-256 et ses métadonnées d’exécution, et la lecture MCP retourne les métadonnées du projet
- **AND** l’accès ne dépend ni de l’association Web–Codex, ni du créateur Web, ni d’un rattachement ou d’un grant
- **AND** ces appels ne créent ni RUN, ni rattachement, ni association, ni autorisation

#### Scenario: Observer l’état depuis le chat du projet

- **GIVEN** un profil Codex actif et authentifié sans rattachement, grant ni association Web–Codex ouvre un chat à la racine canonique d’un projet `READY`
- **WHEN** il appelle l’observation par CLI natif ou MCP avec l’identifiant interne du projet
- **THEN** CAB MUST appliquer le même contrôle de consultation et vérifier le connecteur pour le MCP
- **AND** CAB retourne le contrat d’observation existant, y compris si l’état déclaré est absent ou si les preuves sont insuffisantes
- **AND** CAB respecte `include_lower` et les contrôles d’initialisation et de transition restent applicables à leurs propres appels

#### Scenario: Refuser un contexte hors périmètre

- **WHEN** le profil est inactif ou non authentifié, le projet est inconnu ou hors `READY`, ou que le contexte natif requis est absent, non vérifiable ou divergent de la racine canonique, ou que le connecteur MCP applicable est invalide
- **THEN** CAB refuse la consultation même si la requête indique la bonne racine ou le bon identifiant

#### Scenario: Révoquer une autorisation

- **WHEN** un droit de consultation est retiré ou le compte est désactivé
- **THEN** la révocation s’applique aux opérations qui utilisent ce droit et la désactivation empêche toute consultation par le compte

#### Scenario: Isoler la consultation des opérations à effet

- **WHEN** un profil sans droits de travail peut résoudre un prompt et lire les métadonnées du projet
- **THEN** les contrôles existants continuent de s’appliquer à l’ouverture et à la reprise d’un RUN, à l’ajout et à l’activation d’un mandat, aux écritures, à la publication et aux opérations hôte
- **AND** la consultation du catalogue des mandats conserve ses propres règles

### Requirement: Codes et variantes de PROMPT
Le résolveur MUST admettre les codes actifs, les aliases GCM et GCMP vers GSCM et GSCMP, ainsi que CISMx, 1CISMx, CISMPx et 1CISMPx, avec un entier décimal ASCII positif sans zéro initial. Le préfixe 1 MUST conserver le RUN et borner le cycle à un change et sa clôture. RDB MUST se résoudre en mode direct.

#### Scenario: RDB direct et variantes historiques
- **WHEN** le développeur invoque RDB depuis un projet autorisé
- **THEN** le résolveur charge le Markdown versionné de RDB en mode direct, sans RUN
- **AND** 1CISMP3 conserve le RUN CISMP3 et une limite d’un change

### Requirement: Distribution et références en exécution
Le paquet CAB MUST exposer la commande source PROMPT, le skill invocable par `$prompt` et son manifeste de marketplace. L’agent MUST résoudre également les références imbriquées via CAB et appliquer le profil CAB distribué correspondant à la procédure. Il MUST distinguer la consultation de l’exécution et respecter les préconditions de la procédure.

#### Scenario: Renvoi historique entre procédures
- **WHEN** un prompt résolu renvoie à un autre prompt par un ancien chemin déclaré dans DEVOPS.md
- **THEN** l’agent résout ce renvoi auprès du même catalogue CAB et poursuit selon le protocole distribué

### Requirement: Corpus livré sans TED

Le corpus distribué par CAB MUST exclure le prompt TED et son entrée d’index.

#### Scenario: Examiner le corpus de la livraison CAB

- **WHEN** le paquet CAB est construit
- **THEN** le corpus distribué ne contient ni le document TED ni son entrée d’index

### Requirement: Corpus de prompts CAB indépendant de DEVOPS.md

Les prompts distribués, leur index et leurs références de coordination MUST
être dépourvus de renvoi à DEVOPS.md. Les références entre procédures MUST
désigner le catalogue CAB. Le cadrage d'environnement et les autorisations
MUST suivre les règles applicables au projet réel.

#### Scenario: Charger un cadrage de codage depuis le catalogue
- **WHEN** une procédure CAB actuelle renvoie à un autre prompt ou au cadrage codeur
- **THEN** l'agent résout la référence depuis CAB sans consulter un fichier projet pour localiser la procédure.

### Requirement: Inventaire de nettoyage contrôlé du projet

NCP et NCPP MUST examiner les chemins dans la racine autorisée en
lecture seule. Ils MUST fonder leurs propositions sur les cadrages,
OpenSpec, le code et ses consommateurs. Chaque suppression MUST attendre
une validation explicite du développeur portant sur des chemins précis
et leur justification. Une limite de lecture ou un usage incertain MUST
être signalé.

#### Scenario: Inventaire direct ou piloté

- **WHEN** le développeur invoque NCP ou NCPP
- **THEN** PROMPT MUST résoudre respectivement le mode direct ou piloté. Le processus inventorie sans modifier le projet

#### Scenario: Sources obsolètes et fichiers étrangers

- **WHEN** un fichier est démontré obsolète ou un artefact sans usage pour le projet est établi
- **THEN** le prompt MUST présenter son chemin, la raison, les preuves et les contrôles du lot. Pour un dossier, la proposition MUST couvrir ses descendants

#### Scenario: Approbation limitée

- **WHEN** le développeur valide un lot précis
- **THEN** le prompt MUST revérifier sa portée et son état courant avant toute suppression autorisée

### Requirement: Orientation rapide vers le nettoyage contrôlé

DOP et DOPP MUST rechercher rapidement des indices de chemins étrangers
ou obsolètes dans la racine du projet. Ils MUST rapporter les constats et
les limites de l’échantillon avant de proposer NCP ou NCPP.

#### Scenario: Indices lors du diagnostic

- **WHEN** le diagnostic observe des résidus ou des sources possiblement obsolètes
- **THEN** DOP MUST orienter vers NCP et DOPP vers NCPP, en préservant leur phase d’analyse en lecture seule

### Requirement: Factorisation contrôlée d’archives OpenSpec
FCM et FCMP MUST inventorier le référentiel et justifier les regroupements. La correspondance MUST couvrir exigences, tâches, preuves et contributions SGS. Un change dédié MUST tracer les lots et leur reprise. Chaque remplacement MUST passer les douze étapes de son RUN et fournir un rapport SGS vérifié. Les preuves utiles et leurs références MUST être conservées avant le retrait.

#### Scenario: Nouveau change de remplacement
- **WHEN** un remplacement est approuvé
- **THEN** il entre dans son propre RUN et clôture avec son rapport SGS

### Requirement: Retrait après clôture des remplacements
Les chemins exacts MUST être approuvés par le développeur avant retrait par la procédure CAB à l’étape 10 du RUN autorisé. Les essais MUST écrire exclusivement dans l’atelier sous /tmp et être nettoyés à l’étape 10.

#### Scenario: Un remplacement ou une reprise est incomplet
- **WHEN** une exigence, une tâche, une preuve, un rapport SGS de remplacement ou une validation manque
- **THEN** le prompt maintient l’archive et explique le point à résoudre

#### Scenario: Une référence ou une preuve de provenance reste à traiter
- **WHEN** la couverture des tâches et les rapports SGS sont confirmés mais qu’une référence ou une preuve de provenance n’est pas encore vérifiée
- **THEN** FCM et FCMP MUST indiquer le point restant à traiter et conserver l’archive.

### Requirement: Orientation vers la factorisation OpenSpec
DOP et DOPP MUST évaluer rapidement la pertinence d’un regroupement à partir du référentiel OpenSpec. DOP et GSCM MUST orienter vers FCM si le diagnostic le justifie. DOPP et GSCMP MUST alors orienter vers FCMP.

#### Scenario: Le diagnostic relève des archives qui se chevauchent
- **WHEN** le diagnostic trouve des recouvrements plausibles ou plusieurs archives portant une même capacité
- **THEN** il explique l’indice et recommande le prompt du mode applicable sans le déclencher

### Requirement: Invocation ciblée de RCF et RCFP
RCF et RCFP MUST désigner un seul change et la révision active du prompt. Les deux modes MUST suivre un RUN complet sous NV. DOP et DOPP MUST proposer le mode correspondant lorsque les validations existantes ne suffisent plus, avec accord explicite avant tout transfert.

#### Scenario: Rapport manquant seul
- **WHEN** un rapport peut être récupéré depuis des preuves valides
- **THEN** le diagnostic oriente vers SGS

#### Scenario: Reprise complète justifiée
- **WHEN** des anomalies vérifiées imposent de revalider le change
- **THEN** le diagnostic propose RCF ou RCFP avec l’identifiant exact, les preuves et les limites

### Requirement: Procédures compatibles avec le profil de session CAB

Les prompts de codage MUST suivre l’ordre du profil enregistré. Les exemples de cadrage versionné MUST déclarer les prompts dans `action_prompts` et les mandats de RUN dans `mandates`. La mise à niveau des documents distribués MUST préserver les révisions locales divergentes.

#### Scenario: Clôturer un change dans le profil courant

- **WHEN** les tâches et la résolution du blocage sont prouvées et l’archive est vérifiée à l’étape 9
- **THEN** le bilan obsolète et ses références sont traités à l’étape 10 avant la Publication de l’étape 11
- **AND** CAB produit les rapports statistiques à l’étape 12 et ces rapports ne conditionnent pas le Nettoyage.

#### Scenario: Cadrer une livraison de projet avec SCM

- **WHEN** un développeur demande SCM et CICDF avec CABU
- **THEN** le cadrage déclare SCM comme prompt, CAB et CICDF comme mandats du RUN et CABU comme activation extérieure au cycle après clôture.

### Requirement: Formalisation de l’intention du projet

IDP MUST s’exécuter en session directe pour un projet à l’état `intention`.
Il MUST établir le besoin, les personnes concernées, le résultat observable et
les questions ouvertes. Il MUST présenter le texte et obtenir sa validation
explicite avant de créer ou compléter `PROJECT.md`, en préservant le contenu utile.

#### Scenario: Fiche d’intention validée
- **GIVEN** un besoin identifié et un projet sans fiche d’intention
- **WHEN** le développeur valide le texte proposé
- **THEN** IDP écrit le seul contenu validé dans `PROJECT.md` et recommande EDP pour le début du cadrage.

#### Scenario: Informations insuffisantes
- **WHEN** le besoin reste à établir ou la validation manque
- **THEN** IDP MUST laisser le fichier intact et restituer les questions indispensables.

### Requirement: Prompts propres aux jalons spécificatifs

CAB MUST distribuer SIP/SIPP pour spécifier intégralement un projet au cadrage
mature sans travail spécificatif engagé, CSP/CSPP pour compléter un référentiel
sur écarts constatés et DIC/DICP pour déclarer tous les changes initiaux d’un
projet au référentiel mature. Chaque couple MUST partager son contrat métier.
Sa variante pilotée MUST appliquer le protocole CAB et transmettre ACSP.

#### Scenario: Spécification initiale
- **GIVEN** un cadrage mature et aucune spécification ni rédaction significative de change
- **WHEN** SIP ou SIPP est mandaté
- **THEN** il couvre le périmètre global avec le framework configuré et vérifie la traçabilité et la validité du référentiel.

#### Scenario: Référentiel partiel ou incomplet
- **WHEN** CSP ou CSPP est mandaté pour des écarts vérifiés aux états `specifying` ou ultérieurs
- **THEN** il réutilise les capacités pertinentes et complète seulement les spécifications nécessaires.

#### Scenario: Première déclaration exhaustive
- **GIVEN** un référentiel mature et aucun change initial déjà déclaré
- **WHEN** DIC ou DICP est mandaté
- **THEN** il prépare les changes couvrant tout le périmètre initial avec dépendances, tâches et critères, sans implémentation.

### Requirement: Orientation des diagnostics par état du projet

DOP et DOPP MUST lire `PROJECT_STATE` et corroborer le jalon avec les faits
du projet avant d’orienter. Ils MUST conserver les diagnostics et prérequis
existants, signaler les écarts et rester en lecture seule. DOPP MUST proposer
IDP et EDP en direct et la variante pilotée des autres prompts applicables.

#### Scenario: Premiers jalons et rattrapage
- **WHEN** l’état corroboré est `intention`, `framing`, `framing_complete`, `specifying` ou `specification_complete`
- **THEN** la première orientation métier applicable suit respectivement IDP, EDP, SIP/SIPP, CSP/CSPP ou DIC/DICP.
- **AND** les écarts résiduels de changes après déclaration initiale conduisent à GSCM/GSCMP côté couverture et les écarts canoniques exigent le mode référentiel explicite.

#### Scenario: Réalisation, livraison et exploitation
- **WHEN** le projet est en réalisation ou déjà livré et qu’il reste des changes ouverts
- **THEN** DOP et DOPP proposent CISM/CISMP pour un change admissible et signalent les bloqueurs.
- **AND** une demande explicite sur un projet en exploitation peut orienter vers SCM/SCMP.

#### Scenario: Preuves insuffisantes
- **WHEN** la clé est absente, invalide ou incompatible avec les faits
- **THEN** le diagnostic restitue l’écart et choisit les seules orientations étayées sans écrire la variable.

### Requirement: Réévaluation de l’état aux jalons du parcours

Les prompts du parcours MUST appliquer la réévaluation à la restitution ou
au jalon effectivement vérifié prévu par le protocole CAB. Ils MUST NOT
enregistrer une transition à partir d’une recommandation, d’un lot
intermédiaire ou d’une preuve absente.

#### Scenario: Conclusions de DOP ou DOPP
- **WHEN** le diagnostic est restitué
- **THEN** il indique le jalon déclaré, le jalon proposé et les preuves ou désaccords sans écrire la variable.

#### Scenario: Cadrage proposé et cadrage appliqué
- **WHEN** EDP restitue ses observations
- **THEN** il donne un avis sur le jalon constaté.
- **AND** après application et validation effectives dans le mandat documentaire, ce mandat MUST réévaluer la maturité réelle.

#### Scenario: Spécifications, réalisation, livraison et exploitation
- **WHEN** une fiche d’intention, un référentiel, les changes initiaux, le début de la réalisation, la première publication, l’exploitation ou le retrait sont vérifiés sur le périmètre du projet
- **THEN** la procédure responsable MUST réévaluer l’état à partir des preuves du jalon.
- **AND** son enregistrement requiert le mandat d’écriture correspondant.

### Requirement: Utilisation des faits de progression par DOP, DOPP et EDP

DOP et DOPP MUST restituer en lecture seule le jalon déclaré, les compteurs
observés et une progression prouvée éventuelle. EDP MUST donner un avis sur la
maturité et prévoir la réévaluation après application du cadrage validé. Le
diagnostic MUST NOT réexaminer les jalons inférieurs sans demande explicite.

#### Scenario: Révision documentaire après la première publication
- **GIVEN** un projet ayant déjà atteint `operational`
- **WHEN** DOP ou EDP examine une nouvelle évolution
- **THEN** l’observation des changes et du cadrage conserve le jalon déjà atteint.

### Requirement: Application des conventions ACL aux écritures OpenSpec

Les prompts qui créent, modifient, archivent ou retirent des changes ou des spécifications MUST appliquer la révision active d’ACL au périmètre autorisé. Ils MUST préserver les codes attestés, les identifiants de sous-lots et leurs preuves, et réconcilier la carte et le registre lorsqu’ils sont exploitables et affectés. Une attribution, une consolidation de code, une initialisation ou une convergence globale MUST attendre la validation explicite du volet ACL correspondant.

#### Scenario: Nouveau change sans code attesté

- **WHEN** la création d’un change sans code attesté est autorisée
- **THEN** le prompt utilise l’identifiant technique et le repère « code non attribué » dans les supports exploitables et rattache les unités aux tâches sans créer d’identifiant de sous-lot définitif
- **AND** un support absent ou squelettique reste en attente d’ACL

#### Scenario: Amendement d’une spécification

- **WHEN** une écriture autorisée du canon affecte le périmètre, la couverture ou les dépendances d’un change
- **THEN** le prompt vérifie et réconcilie les seules entrées affectées des supports exploitables à partir des sources

#### Scenario: Retrait d’une archive remplacée

- **WHEN** SCM, SCMP, FCM ou FCMP prépare un retrait
- **THEN** le prompt fait vérifier et approuver la correspondance des chemins, codes, sous-lots, tâches, preuves et destinations, en préservant les codes retirés comme réservations historiques
- **AND** il conserve l’archive si une correspondance manque ou si les supports nécessaires ne permettent pas une conservation vérifiable
- **AND** après le reçu, il vérifie les correspondances historiques, les liens, le registre et la carte

### Requirement: Reprise RCF et RCFP avec conservation de l’historique

Une nouvelle reprise RCF ou RCFP MUST conserver les artefacts, les cases historiques, les preuves et les rapports statistiques existants. Elle MUST utiliser des preuves nouvelles et suivre le parcours SCM ou SCMP sous NV. Le cadrage MUST conserver la révision de RCF ou RCFP, son empreinte et la cible d’origine.

#### Scenario: Cible archivée

- **WHEN** le développeur valide le plan d’une reprise visant un change archivé
- **THEN** le prompt crée ou réutilise un seul successeur cohérent, enregistre sa filiation et préserve l’archive d’origine
- **AND** le successeur suit les conventions ACL et produit son propre rapport de qualification

#### Scenario: Cible ouverte

- **WHEN** le développeur valide le plan d’une reprise visant un change ouvert partiellement réalisé
- **THEN** le prompt réutilise sa cible et décrit les tâches à requalifier en conservant les preuves antérieures
- **AND** il distingue les résultats actuels et les preuves historiques dans la restitution

### Requirement: Attribution de consultation aux profils associés au créateur Web

CAB MUST gérer le droit révocable de consultation du projet pour les profils Codex admissibles associés à son créateur Web vérifié. CAB MUST réconcilier ces droits au passage à `READY`, à la mise à jour et après l’activation d’une association. La réconciliation MUST être idempotente et préserver les révocations explicites. La consultation native des prompts et des métadonnées MCP MUST rester indépendante de cette attribution.

#### Scenario: Créer un projet Web avec un profil associé

- **WHEN** un projet créé depuis le Web par un compte ayant une association vérifiée passe à `READY`
- **THEN** le profil associé obtient le droit de consultation existant, soumis aux contrôles de contexte et de racine sur les opérations qu’il couvre

#### Scenario: Rattraper un projet historique vérifiable

- **WHEN** CAB réconcilie un projet historique `READY` dont le créateur et les destinataires sont vérifiés et sans révocation applicable
- **THEN** CAB attribue le droit de consultation une seule fois
- **AND** le périmètre de travail, la modification du projet et le droit d’ouvrir un RUN restent indépendants de ce droit

#### Scenario: Révoquer un droit attribué automatiquement

- **WHEN** un administrateur révoque explicitement le droit de consultation d’un profil sur un projet
- **THEN** les relances et nouvelles associations ne le réattribuent pas automatiquement

### Requirement: Priorité et second inventaire pour un lot FCM

FCM et FCMP MUST inventorier OpenSpec et les preuves CAB et SGS en lecture
seule. En l’absence de cible, ils MUST prioriser une lacune de réalisation
avérée parmi les changes pouvant progresser, puis une lacune de traçabilité.
Une absence normale ou une donnée indisponible MUST rester distinguée d’une
lacune avérée.

#### Scenario: Cible déterminée

- **WHEN** la cible a été indiquée par le développeur ou sélectionnée par le prompt
- **THEN** le prompt MUST refaire un inventaire centré sur cette cible dans tout le référentiel
- **AND** le prompt MUST proposer les changes compatibles avec les preuves de recouvrement, les limites et les exclusions.

#### Scenario: Aucune lacune éligible

- **WHEN** aucune lacune avérée ne justifie une sélection sans cible
- **THEN** le prompt MUST restituer ce résultat sans créer de change.

### Requirement: Parcours d’exécution des prompts distribués

Le corpus distribué MUST déclarer les parcours utilisables pour chaque prompt
et le résolveur MUST les restituer. Le parcours dans le chat MUST préserver
les diagnostics et consultations sans RUN. Un prompt MAY analyser dans le chat
avant une ouverture autorisée, ou contribuer à un RUN auquel il est rattaché.
Une entrée locale sans déclaration MUST conserver son parcours historique.
Toute ouverture effective reste soumise au mandat de base défini dans le
catalogue Actions.

#### Scenario: Diagnostic en lecture seule

- **WHEN** le développeur invoque RDB
- **THEN** le résolveur indique le parcours dans le chat et aucune ouverture de RUN n’a lieu

#### Scenario: Préparer une transition vers un RUN

- **WHEN** le développeur invoque une procédure qui prévoit une analyse puis une ouverture
- **THEN** le résolveur restitue ces parcours et la procédure conserve les validations avant ouverture

### Requirement: Autorisations de commit, de publication et de livraison sous SCM et SCMP

L’invocation de SCM ou SCMP et la validation du périmètre de travail MUST NOT
autoriser à elles seules un commit, une publication ou une livraison. Le commit
local seul MUST être demandé explicitement par le développeur. La publication
ou la livraison MUST être autorisée par le mandat applicable donné par le
développeur ou par sa demande explicite. CAB MUST respecter la portée de cette
autorisation et les protections du RUN.

#### Scenario: Session de codage sans effet autorisé

- **WHEN** le développeur invoque SCM ou SCMP et valide le périmètre sans demander de commit, de publication ni de livraison
- **THEN** la session applique le parcours local sans commit, tag, envoi ni livraison

#### Scenario: Demande de commit local uniquement

- **WHEN** le développeur demande uniquement un commit local
- **THEN** cette demande autorise le commit dans son périmètre et MUST NOT autoriser tag, envoi ou déploiement

#### Scenario: Mandat de publication ou de livraison explicite

- **WHEN** le développeur autorise la publication Git ou la livraison
- **THEN** la session cadre et exécute uniquement les effets autorisés et conserve leurs preuves
