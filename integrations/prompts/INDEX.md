# Index des prompts

Cet index recense tous les fichiers du dossier de prompts indiqué dans `DEVOPS.md`
du projet concerné. Les chemins de la colonne « Fichier » sont relatifs à ce dossier.
Chaque sigle est unique et peut être utilisé pour désigner rapidement le fichier correspondant.

## Ordre de lecture et place de la Development Map

Tous les prompts du catalogue appliquent l’ordre d’`AGENTS.md`, pour les
seules sources nécessaires au périmètre autorisé :

1. `AGENTS.md` ;
2. `PROJECT.md` ;
3. `TECHNICAL.md` ;
4. `BUILD.md` ;
5. `DEVOPS.md` ;
6. `DEVELOPMENT_MAP.md` à la racine, pour les lots, changes et dépendances concernés ;
7. la configuration, les spécifications et les changes OpenSpec applicables ;
8. les conventions applicables du projet ;
9. le code, les tests et la documentation concernés, dont `README.md` si nécessaire.

`DEVELOPMENT_MAP.md` fait partie des cadrages du projet cible. Cette synthèse
de navigation et d’aide à la décision relie les codes de lot, les changes actifs
et archivés, leurs ensembles et sous-ensembles, dépendances et avancements.
Sa lecture après `DEVOPS.md` et avant OpenSpec ne change pas la priorité des
sources de vérité et des preuves. Revérifier les informations déterminantes
contre OpenSpec et les preuves accessibles, dont les `BLOCKERS.md` applicables ;
signaler toute divergence et la résoudre avant d’utiliser l’information concernée.
Distinguer avancement documentaire, réalisabilité, validation, livraison et activation.

Cet ordre s’applique au démarrage et aux nouvelles lectures nécessaires lors
d’une reprise. En pilotage, l’orchestrateur l’inclut dans les mandats de lecture,
en respectant les préconditions du protocole avant toute lecture du projet. Il ne modifie
ni le périmètre, ni les validations, ni les écritures autorisées par le prompt.

Si la carte est absente, vide ou réduite à un squelette, y compris à son nom
et au nom du projet, le signaler et recommander `ACL`, sans le lancer
automatiquement. Poursuivre le travail autorisé à partir des sources et preuves
accessibles, sans créer ni remplir la carte. Un fichier illisible reste
`NON VÉRIFIABLE` ; il n’est pas assimilé à une absence. Un document partiel
exploitable conserve ses informations vérifiées, sans reconstruction globale.

Lors d’ACL, ce constat alimente le rapport du processus en cours, sans
invocation récursive ; toute écriture attend la validation explicite du volet
concerné. Pour les statistiques CAB, la carte fournit uniquement le contexte du projet : elle
n’est pas une source de mesures statistiques et ne change ni les sources de
calcul, ni les exclusions du rapport.

## Mode d'exécution

Le prompt SCM est un processus de session de codage ; il ne constitue pas une
demande de pilotage d'un agent de codage par un agent orchestrateur ou de délégation.
Le contrat CAB distribué reste obligatoire selon le mode direct ou piloté invoqué.
Lorsqu'une session SCM est demandée à un agent. Celui-ci devient implicitement l'agent de codage qui effectue lui-même le travail autorisé.
Un pilotage d'agent de codage via le protocole de pilotage du projet par un agent orchestrateur ne doit pas être déduit des fichiers de cadrage du projet
ou de la seule présence de ces composants. Il nécessite une demande explicite pour la session concernée.
Les trois processus directs SCM/CISM/ISM utilisent le profil direct CAB obligatoire,
sans déclencher de pilotage OpenCode. SCMP/CISMP/ISMP/ACSP utilisent CAB piloté
autonome ; aucune alternative de protocole n’est retenue pour ces sept prompts.

## Exécution efficace de SCM et SCMP

SCM et SCMP appliquent la règle canonique
[Exécution efficace et réutilisation des preuves](SCM.md#exécution-efficace-et-réutilisation-des-preuves).
Elle borne les relectures et réexécutions aux éléments affectés, sans retirer
la validation globale finale, les gardes CAB ou les contrôles de livraison.
Elle ne déclenche aucun prompt et ne modifie pas implicitement les autres processus.

## Development Map et progression des sessions

SCM, SCMP, ISM, ISMP, CISM, CISMP, ACSP, GSCM, GSCMP, PPSC, PPSCP,
SPCM, SPCMP, RSM, RSMP, RCAM, RCAMP et CGP portent le contrat commun
« Development Map et registre des codes de lot ». Ce contrat de maintenance
conditionnelle complète l’ordre de lecture commun à tous les prompts ; il
ne s’étend pas aux autres processus. Après la lecture préalable de la carte,
ces sessions examinent `openspec/BATCH_CODES.md` lors de l’analyse OpenSpec,
lorsqu’il existe et est non vide, dans les limites de leur mandat.
Le choix d’un change ou d’une capacité à préparer respecte d’abord les
contraintes du développeur et les réservations,
puis favorise les travaux réalisables sur leurs prérequis actuels vérifiés,
leur effet de déblocage et une progression vérifiable. Les faits déterminants
sont revérifiés avec OpenSpec, les preuves et les `BLOCKERS.md` applicables.

La maintenance est déclenchée par une création autorisée de change, une
modification autorisée d’un change existant ou d’une spécification affectant
périmètre, tâches prévues, couverture documentaire ou dépendances, une tâche
validée puis cochée ou un archivage autorisé réussi. Elle couvre aussi le
constat ou la résolution d’un blocage sur preuves (dont un `BLOCKERS.md`
autorisé), la mise en place autorisée et vérifiée d’un prérequis modifiant
la réalisabilité, ainsi qu’une nouvelle preuve de revalidation ou l’invalidation
d’une preuve affectant une information actuelle de validation, de disponibilité
ou de réalisabilité. Chaque document utilisable est amendé uniquement si son
contenu est affecté, sur preuves datées, en préservant les états historiques.
Une preuve positive ne prouve que ses critères vérifiés, sans nouvelle livraison
ni modification des cases d’une archive. Les codes existants sont conservés ;
un change sans code est identifié explicitement comme tel, sans attribution
automatique. Vérifier les amendements avant l’unité métier suivante ou la
restitution finale ; les mandats documentaires distincts peuvent se succéder
pour traiter le delta. Pour une clôture de blocage, traiter le delta avant de
libérer les ressources nécessaires. Si une autorisation manque, qu’un gel
demeure ou qu’une écriture sûre est impossible, consigner les amendements en
attente et leurs motifs dans les seules sorties déjà autorisées, sans annoncer
une maintenance réussie ni rouvrir automatiquement une session clôturée.
Après archivage, vérifier aussi les amendements avant le commit local ou les
publications prévus. Cette vérification ne
transforme pas un blocage en clôture réussie. Sous mandat autonome CAB, le codeur écrit dans le cadrage initial sans validation
intermédiaire ; les protections des écritures concurrentes restent applicables.
Les mandats unitaires par fichier restent propres aux RUN historiques.

Pour chaque fichier absent ou vide, le suivi invite simplement le développeur
à exécuter ultérieurement ACL pour générer ou compléter les deux fichiers.
La session ne crée ni ne remplit ce fichier et ne lance pas ACL automatiquement ;
elle poursuit le travail autorisé à partir des preuves accessibles. Une entrée
sans code appelle également ACL pour son attribution. Dans le diagramme, son
identifiant technique sert de repère provisoire « code non attribué », avec un
style distinct ; dans le registre, l’entrée provisoire est séparée des
correspondances vérifiées. Après attribution validée, remplacer ce repère par
le code attesté et actualiser les liens sans doublon ni renumérotation.

Un squelette (titres seuls, tableaux sans entrée réelle, diagrammes vides ou
textes d’attente) est non initialisé : recommander ACL et ne pas le remplir.
Un document exploitable mais incomplet contient au moins une entrée identifiant
un change réel avec une source vérifiable : seules les entrées affectées par
la session peuvent être amendées, sans complétion ou reconstruction globale.
Chaque fichier est traité indépendamment ; si l’autre est inutilisable,
limiter les contrôles croisés et restituer la couverture partielle. Une anomalie
localisée laisse utilisables les autres entrées vérifiées. Ne pas déduire de
l’absence d’un change dans un document incomplet qu’il est réalisé ou sans dépendance.

La maintenance relève de l’autorisation propre au prompt, sans réappliquer le
rapport et la validation d’ACL ; ses décisions préalables et mandats restent
requis. Lors de l’exécution d’ACL, toute écriture, y compris du registre, exige
au contraire la validation explicite du volet concerné après rapport.
Les diagnostics restent en lecture seule, et les interdictions de sélection,
de coche ou d’archivage
propres à chaque prompt restent applicables. Aucun blocage réel ni rapport de
blocage requis n’est masqué pour améliorer artificiellement la progression.

## Codes de lot lors des créations et amendements de changes

ACSP, CGP, CISM/CISMP, GSCM/GSCMP, ISM/ISMP, PPSC/PPSCP, RCAM/RCAMP,
RSM/RSMP, SCM/SCMP et SPCM/SPCMP imposent la lecture de la première partie
d’`ACL.md` avant toute création ou tout amendement autorisé d’un change,
y compris de ses tâches ou rapports. Les codes attestés sont conservés ;
les propositions suivent les familles existantes et le domaine documenté
du change, sans série générique ni sigle arbitraire. L’unicité d’une allocation
proposée est vérifiée sur les changes actifs, les archives et les réservations.
La création ou l’amendement d’un change n’autorise aucune attribution ni
consolidation de code : le rapport et la validation explicite d’ACL restent
requis. Sans code attesté, conserver le repère « code non attribué » et
recommander ACL. Après attribution validée, appliquer le préfixe du titre et
actualiser le registre en fin du volet autorisé selon ACL. La maintenance
conditionnelle des documents existants conserve son autorisation distincte.
Cette règle ne lance pas ACL et n’étend aucun droit d’écriture, notamment
dans une archive ou une phase de lecture seule.

## Sous-lots : convergence globale et maintien dans les changes

ACL définit la convention `<CODE>-SL<NN> — <Libellé descriptif>` et assure
la convergence documentaire de tous les changes actifs et archivés, après
inventaire global, rapport et validation explicite de ce volet. Son
troisième volet régénère ou complète les seuls supports approuvés, avec
correspondances des anciens repères et préservation des tâches et preuves.

Les 18 prompts ci-dessus appliquent cette même règle aux unités créées,
affectées ou nécessaires dans leur périmètre autorisé. Ils lisent la
troisième partie d’ACL, maintiennent les rattachements aux tâches, critères,
états et preuves dans le support de référence, et conservent les identifiants
sans renumérotation ni réutilisation. Une validation partielle ne clôture
pas une tâche incomplète. Les décisions sur les codes de lot restent
distinctes de la numérotation des sous-lots. Une phase de lecture seule ou
une interdiction d’amender les tâches d’une archive demeure applicable.
DOP/DOPP recommandent ACL pour un besoin démontré de convergence, sans
l’exécuter. Aucun prompt de session ne lance une normalisation globale.

## Cycle des sessions de codage

Les sessions directes SCM/ISM et leur cycle CISM, ainsi que les sessions
pilotées SCMP/ISMP, leur cycle CISMP et le cadrage ACSP, appliquent une
réalisation par lots de tâches liées dès qu'une validation commune est utile,
même si elles sont testables séparément ; une tâche sans lien utile reste isolée.
Identifier les liens, dépendances et critères, puis réaliser, tester, corriger
si nécessaire, retester et valider sur preuves avant de cocher chaque tâche
selon ses critères et de passer à l'unité suivante. Après les unités de réalisation,
exécuter la validation globale finale, puis cocher ses tâches sur preuves avant
archivage ou clôture réussie. Toute preuve invalidée entraîne la remise en
attente des tâches concernées, leur correction et leur revalidation.
Sous CAB autonome, le codeur réalise les validations locales et présente les
preuves à la revue finale du parent ; les mandats unitaires ne concernent que
les RUN historiques non migrés.

Lorsqu'une dépendance de développement manque, les tâches concernées restent
non cochées ; poursuivre les unités indépendantes autorisées. SCM et SCMP
traitent les dépendances nécessaires à leur mandat et sollicitent la validation
explicite du développeur pour toute extension de périmètre ou spécification
supplémentaire, puis reprennent la cible initiale après validation. Une
impossibilité ou un refus est rapporté sans déclarer le mandat achevé.

Pour CISM/CISMP et ISM/ISMP, avant adoption d’une cible, appliquer la [recherche commune](CISM.md#recherche-avant-de-conclure-à-labsence-de-candidat) :
élargir au-delà des premiers candidats bloqués et vérifier les prérequis
réalisables. Sans cible adoptée, un checkpoint reprend la sélection. L’absence
de candidat exige la couverture justifiée de tout l’inventaire autorisé ;
une recherche incomplète ne justifie pas un choix limité à pause ou arrêt.
Présenter les arbitrages concrets de déblocage lorsqu’ils existent.

Pour CISM, CISMP, ISM et ISMP, après épuisement des unités d’une cible imposée
ou adoptée, ou absence de candidat ainsi démontrée, demander explicitement
le choix entre pause et arrêt habituel seulement après communication du bilan
argumenté d’impossibilité et vérification des alternatives autorisées, avec désarmement
du RUN lorsqu'il existe. Sans décision, ne choisir aucune branche. Le change
reste ouvert, sans archivage forcé ni réussite globale. Préserver les preuves,
les protections des effets incertains et les autres RUN. La reprise est
explicitement demandée ; une notification ne lève pas automatiquement la pause.

Dans CISM/CISMP et ISM/ISMP, après clôture pour dépendances manquantes,
une nouvelle invocation générale relance la sélection argumentée parmi les changes actuellement réalisables dans
le périmètre autorisé. Le checkpoint précédent est réconcilié et conservé ; il
n'impose pas l'ancienne cible. Une interruption sans clôture ou une demande
visant explicitement un change conserve cette cible. Une limite à un change
borne le travail de l'invocation, sans désigner le change historique. Les
validations propres au prompt restent requises ; aucun redémarrage automatique
ni abandon des preuves de l'ancien change n'est autorisé.

Le bilan de dépendances est obligatoirement enregistré avant libération dans
`openspec/changes/<change>/BLOCKERS.md`, avec un lien dans le `tasks.md`
existant et une référence dans le checkpoint lorsqu'il existe. Il conserve
les constats datés et détaille chaque tâche non validée, toutes ses dépendances
bloquantes, les preuves, la phase empêchée et les conditions vérifiables de
reprise. Toute nouvelle sélection ou reprise lit ce rapport pour les candidats
examinés et revérifie l'état actuel par des contrôles ciblés autorisés.
Le bilan classe chaque candidat : `TOUJOURS BLOQUÉ`, `PARTIELLEMENT RÉALISABLE`,
`FINALISABLE` ou `ÉTAT NON VÉRIFIABLE`, sans confondre prérequis disponibles
et validation globale réussie. En pilotage, rapport et lien sont écrits par
l'agent de codage sous mandats distincts ; l'orchestrateur vérifie les preuves.

En session directe, après chaque création ou mise à jour de `BLOCKERS.md`
pour clôture de blocage,
faire vérifier par CAB son rapport local automatique avant libération, sans rédaction LLM.
Ce rapport couvre le change encore ouvert avec ses preuves, ses six sections
statistiques et des `N/A` motivés pour les mesures absentes ; l'archivage reste
en attente. À la poursuite du change, conserver et amender les entrées datées
par session ou RUN sans double comptage. Après archivage autorisé et réussi,
amender ce même rapport dans l'archive avec les résultats finaux, sans effacer
l'historique. L'agent s'en charge sans déclencher de pilotage. Cette
autorisation reste limitée au change déjà autorisé.
Le nom unique imposé pour les rapports statistiques est `STATISTICS.md`.

En session pilotée, la collecte, la génération et la vérification des rapports
après archivage ou arrêt pour dépendances insatisfaites, ainsi que leur
continuité, relèvent de « Statistiques des sessions pilotées » dans
`PROTOCOLE_PILOTAGE`. Les prompts pilotés y renvoient sans redéfinir ces
procédures. Cette règle ne déclenche ni rapport d'archive pour une analyse ou
préparation sans archivage, ni pilotage en mode direct. CAB conserve et projette
les rapports locaux, sans moteur autonome.

Les statistiques appartiennent au service CAB installé. Les STATISTICS.md locaux
sont seuls maîtres, PostgreSQL leur projection. Le service synchronise les changes
et rapports sur édition locale et au moins quotidiennement, conserve les versions
et génère ou amende les rapports individuels et le global automatiquement.
Un change ouvert sans session de codage n’exige aucun rapport individuel.
Le LLM ne rédige ni ne calcule les statistiques et ne lance pas de moteur autonome.
Les périodes sont gérées par le codeur en autonomie ; exceptions et revue finale
seules sollicitent le parent. Les protections et effets incertains sont dans PG.

Après validation sur preuves et coche de toutes les tâches du change, y compris
la validation globale finale, vérifier son archivage réussi et son rapport
individuel `STATISTICS.md`. Tenter la maintenance du rapport global selon
le contrat statistique CAB ; son résultat ne conditionne pas la suppression du bilan `BLOCKER.md`
ou `BLOCKERS.md` devenu obsolète dans ce seul dossier d’archive. L'invocation
des prompts de codage autorise ce nettoyage et le retrait des liens caducs
dans le `tasks.md` existant ; actualiser les références courantes du checkpoint
en conservant la trace historique de résolution. En pilotage, chaque suppression
ou correction de lien relève de l'agent de codage sous mandat unitaire
distinct, vérifié par l'orchestrateur avant le gate et la libération.
Conserver les bilans si un blocage subsiste ou si une preuve manque. Vérifier
le nettoyage avant clôture réussie ou sélection suivante ; s'il échoue,
reprendre ce seul nettoyage sans réarchiver ni déclarer la clôture réussie.

## Commits sur demande explicite uniquement

Sauf restriction explicite, SCM/SCMP autorisent la livraison du seul
périmètre validé et indexé par CAB pour la session. Les autres prompts exigent
une demande explicite avant commit ou livraison. La validation du périmètre
n’absorbe aucun fichier préexistant ou appartenant à un autre RUN.

## Déploiement SCM/SCMP par CAB

CAB porte les opérations Git. Au démarrage, CAB enregistre l’état Git et
rattache le RUN. Réserver les chemins du mandat avec `session_git_reserve`
avant de les modifier. Après chaque étape vérifiée, transmettre seulement les
fichiers modifiés par cette session à `session_git_stage`, dans son index
isolé. Une réservation étrangère ou un fichier préexistant non autorisé
impose de conserver les travaux et de résoudre la protection signalée par CAB.

Pour une livraison autorisée, l’agent direct choisit une version strictement
supérieure selon les conventions du projet. En pilotage, cette décision et la
demande de livraison appartiennent à l’orchestrateur. Transmettre cette version
à `session_delivery_start`, puis suivre le même reçu avec
`session_delivery_status`. CAB prépare le commit, le tag numérique sans
préfixe v, la version de `project.env` et les envois configurés. CAB orchestre
les builds et releases DIU applicables. Le LLM ne lance aucune opération Git
directe ni un cycle CI/CD DIU parallèle.

Sans livraison autorisée, vérifier les modifications locales et rendre les
réservations via le parcours CAB sans livraison. Ne créer ni commit, ni tag,
ni push. Une demande de commit seul n’autorise pas une publication.
Conserver un reçu incertain et le consulter ; ne pas rejouer l’opération.

## Contrats métier des couples direct/piloté

Les dix couples ACSM/ACSMP, CISM/CISMP, DOP/DOPP, GSCM/GSCMP, ISM/ISMP,
PPSC/PPSCP, RCAM/RCAMP, SPCM/SPCMP, RSM/RSMP et SCM/SCMP partagent chacun un
contrat métier porté par leur prompt direct. La variante pilotée le lit en
intégralité et adapte uniquement les acteurs, mandats, réservations, preuves
techniques, état de reprise, paramètres techniques et clôture technique.
Objectifs, conditions d’entrée, autorisations, paramètres métier, livrables,
validations et critères de réussite restent communs ; un rappel dans la
variante ne crée pas de dérogation. Les cinq autres prompts n’acquièrent pas
une variante par cette règle. Une divergence est signalée avant l’action concernée.

L’admissibilité définie dans ISM, SPCM et CISM est commune aux deux modes.
Les réservations préservent la concurrence autorisée mais ne transforment
pas une sélection multiple en sélection unique et ne démontrent pas un manque
de couverture. Réutiliser un change admissible avant toute création limitée
à un besoin résiduel indépendant démontré, sans contourner blocage ou validation.
Une validation automatique reste limitée aux conditions métier du prompt direct.

Les sept prompts de codage ne fixent pas de durée maximale d’exécution. Les instructions
explicites du développeur et les limites techniques réelles restent applicables.
La clôture du seul RUN ne nécessite pas l’arrêt
des autres RUN ; l’arrêt d’une infrastructure partagée conserve ses propres
conditions techniques. Une analyse en lecture seule n’acquiert aucun droit
de test applicatif par le pilotage. Le protocole source reste seul responsable
des solutions techniques et des prévols ; il n’est ni modifié ni propagé ici.

## Protocole des sessions pilotées

ACSP, ACSMP, CISMP, DOPP, GSCMP, ISMP, PPSCP, RCAMP, RSMP, SCMP et SPCMP
définissent des contrats métier indépendants des solutions techniques de
pilotage. `PROTOCOLE_PILOTAGE` désigne le contrat résolu selon `AGENTS.md` du
projet cible. Les deux agents chargent son noyau et les références nécessaires
au mandat avant son initialisation, selon les modalités du profil retenu.
Ce protocole porte
exclusivement les profils techniques, la sélection des modèles, les accords
techniques, la coordination, la maintenance, les prévols, la récupération et
la clôture technique. Chaque prompt conserve ses limites et validations métier.

Le référentiel du protocole est celui désigné par cette résolution.
Les copies consommatrices ne sont pas modifiées directement ; leur propagation
reste une opération distinctement autorisée. Une référence absente ou
incompatible est signalée avant les seules opérations concernées, sans profil
inventé. Le contrat résolu ne désigne pas nécessairement un fichier local.
Une lecture ou modification du corpus ne lance aucune session, opération Git,
maintenance ni propagation. Les autorisations techniques applicables sont
vérifiées dans le protocole sans redemander les accords toujours valides.

## Prompts disponibles

| Sigle | Prompt | Fichier |
|---|---|---|
| `ACSP` | Agent de codage — session pilotée | `ACSP.md` |
| `ACL` | Codes de lot, Development Map et normalisation des sous-lots des changes actifs et archivés — mode direct | `ACL.md` |
| `ACSM` | Analyse de consistance des spécifications et audit ciblé d’un change — modèle | `ACSM.md` |
| `ACSMP` | Analyse de consistance des spécifications et audit ciblé d’un change — pilotée — modèle | `ACSMP.md` |
| `CGP` | Cohérence globale du projet | `CGP.md` |
| `CISM` | Cycle itératif des spécifications — modèle | `CISM.md` |
| `CISMP` | Cycle itératif piloté des spécifications — modèle | `CISMP.md` |
| `DOP` | Diagnostic et orientation du projet — modèle | `DOP.md` |
| `DOPP` | Diagnostic et orientation pilotés du projet — modèle | `DOPP.md` |
| `EDP` | Exploration du projet | `EDP.md` |
| `GSCM` | Analyse de couverture et préparation des changes manquants ; mode référentiel explicite — modèle | `GSCM.md` |
| `GSCMP` | Analyse de couverture et préparation des changes manquants ; mode référentiel explicite — pilotée — modèle | `GSCMP.md` |
| `ISM` | Implémentation des spécifications — modèle | `ISM.md` |
| `ISMP` | Implémentation des spécifications — pilotée — modèle | `ISMP.md` |
| `PPSC` | Préparation de la première session de codage — modèle | `PPSC.md` |
| `PPSCP` | Préparation de la première session de codage — pilotée — modèle | `PPSCP.md` |
| `RCAM` | Revalidation d’un change archivé — modèle | `RCAM.md` |
| `RCAMP` | Revalidation d’un change archivé — pilotée — modèle | `RCAMP.md` |
| `SPCM` | Sélection et préparation du prochain change OpenSpec — modèle | `SPCM.md` |
| `SPCMP` | Sélection et préparation pilotée du prochain change OpenSpec — modèle | `SPCMP.md` |
| `RDB` | Réévaluation des dépendances bloquantes des changes ouverts — lecture seule, mode direct | `RDB.md` |
| `RSM` | Reprise des spécifications — modèle | `RSM.md` |
| `RSMP` | Reprise des spécifications — pilotée — modèle | `RSMP.md` |
| `SCM` | Session de codage — modèle | `SCM.md` |
| `SCMP` | Session de codage — pilotée — modèle | `SCMP.md` |
| `TED` | Travail en Direct | `TED.md` |

Les statistiques appartiennent au service CAB installé. Les STATISTICS.md locaux
sont seuls maîtres, PostgreSQL leur projection. Le service synchronise les changes
et rapports sur édition locale et au moins quotidiennement, conserve les versions
et génère ou amende les rapports individuels et le global automatiquement.
Un change ouvert sans session de codage n’exige aucun rapport individuel.
Le LLM ne rédige ni ne calcule les statistiques et ne lance pas de moteur autonome.
Les périodes sont gérées par le codeur en autonomie ; exceptions et revue finale
seules sollicitent le parent. Les protections et effets incertains sont dans PG.

## Interface statistique CAB

Les statistiques appartiennent au service CAB installé. Les STATISTICS.md locaux
sont seuls maîtres, PostgreSQL leur projection. Le service synchronise les changes
et rapports sur édition locale et au moins quotidiennement, conserve les versions
et génère ou amende les rapports individuels et le global automatiquement.
Un change ouvert sans session de codage n’exige aucun rapport individuel.
Le LLM ne rédige ni ne calcule les statistiques et ne lance pas de moteur autonome.
Les périodes sont gérées par le codeur en autonomie ; exceptions et revue finale
seules sollicitent le parent. Les protections et effets incertains sont dans PG.

## Versions des sept prompts de codage — état courant

| Prompt | Mode CAB | Version propre |
| --- | --- | --- |
| SCM | direct | 1.0.22 |
| SCMP | piloté autonome | 1.0.22 |
| CISM | direct | 1.0.22 |
| CISMP | piloté autonome | 1.0.22 |
| ISM | direct | 0.15 |
| ISMP | piloté autonome | 0.17 |
| ACSP | piloté autonome | 0.16 |

SCM/SCMP/CISM/CISMP reçoivent ici leur première version explicite ; leurs
placeholders de journaux de session ne sont pas des versions du document.
Les variantes numérotées CISM/CISMP héritent du même contrat et conservent
leurs RUN et bornes de sélection ; le raccordement CAB ne les lance pas.

## Référence commune de coordination des sessions

[SESSION_COORDINATION.md](SESSION_COORDINATION.md), version 1.6, est une
référence non exécutable pour SCM/SCMP, CISM/CISMP, ISM/ISMP et ACSP.
Elle fixe les responsabilités et les frontières métier ; CAB distribué fournit son adaptateur et les profils obligatoires de ces sept prompts. Elle ne lance aucun prompt, service
ou pilotage et ne figure pas au catalogue des commandes exécutables.

## Unités développables et coordination CISM/CISMP

Le contrat [CISM](CISM.md#unités-développables-et-autonomie-dans-le-change)
privilégie une unité de réalisation validable et les prérequis débloquants.
[CISMP](CISMP.md#application-pilotée-des-unités-développables-et-de-la-coordination)
l’applique avec les mandats et validations du pilotage. Les choix techniques
internes sont autonomes dans le périmètre adopté ; réservations effectives,
décisions développeur et capacités de coordination disponibles restent vérifiées.

## Dépendances limitées aux opérations concernées

Le contrat de [SCM](SCM.md#portée-opérationnelle-des-dépendances), partagé
avec les autres prompts concernés, distingue conception, réalisation, tests
locaux, intégration et validation finale. Un fournisseur absent ne bloque que
les opérations qui le consomment. Le code et les tests locaux peuvent avancer
sur contrat validé ; les preuves d'intégration et critères globaux restent
explicitement en attente. Avant blocage global, examiner les tâches, parties
utiles et prérequis internes autorisés, sans inventer de contrat ni contourner
permission ou réservation. [ACL](ACL.md#5-dépendances-et-interdépendances) et
[RDB](RDB.md#2-comparaison-des-dépendances-passées-et-actuelles) appliquent cette
analyse sans autoriser d'implémentation.

## Nécessité des dépendances dans les cinq prompts de codage

[CISM](CISM.md#qualification-argumentée-de-la-nécessité-des-dépendances),
CISMP, ISM, ISMP et leur codeur ACSP qualifient chaque besoin par
opération et phase :
`OBLIGATOIRE MAINTENANT`, `DIFFÉRABLE` ou `À DÉTERMINER`. Cette appréciation
sourcée reste distincte de la disponibilité ; elle précise contrôles, risques
et conditions de réévaluation. Sous mandat autonome, le codeur qualifie dans
son cadrage ; seuls les arbitrages hors cadrage reviennent à l’orchestrateur. Les critères, permissions et décisions réservées sont
conservés. SCM/SCMP et les autres invocations autonomes restent exclus de cette
classification ; les sous-jobs autorisés de CISM/CISMP conservent leur contrat.

## Cadrage ACSP du codeur en CISMP et ISMP

[CISMP](CISMP.md#prompt-de-cadrage-de-lagent-de-codage) et
[ISMP](ISMP.md#prompt-de-cadrage-de-lagent-de-codage) font résoudre ACSP depuis
le dossier et l'index déclarés dans DEVOPS.md. L'orchestrateur transmet la
source intégrale à chaque nouvelle session codeur et vérifie son chargement
sur des traces corrélées avant le premier mandat métier. Chemin, version,
empreinte et longueur source identifient le cadrage actif ; un simple accusé
ne suffit pas. Reprise, modification de source et comptes rendus donnent lieu
aux contrôles prévus, via les mécanismes du protocole du projet.

## Méthode de décision des changes

La [méthode commune](SCM.md#méthode-de-décision-par-candidat) fournit une fiche
par candidat : unité utile, résultat et critères locaux, prérequis actuels et
preuves, phases différées, autorisations, risques et décision motivée.
SCM/SCMP, CISM/CISMP, ISM/ISMP, ACSP, SPCM/SPCMP, ACL et RDB la consultent
sans importer les permissions ou la CI/CD de SCM. Le classement distingue
prérequis actuels et finalisation ; une relation sans critère consommateur
courant ne crée aucune obligation future. Contrats et doubles gardent leur
portée exacte. ACSP suit les décisions terminales du parent et applique les
trois qualifications seulement dans les pilotages CISMP/ISMP.
SCM/SCMP appliquent cette méthode aux unités et dépendances d’un objectif
déjà défini, sans choisir de change de remplacement. La recherche élargie
avant absence de candidat relève de CISM/CISMP et ISM/ISMP.
L’entrée en réalisation repose sur une unité utile vérifiable, jamais sur la
possibilité d’archiver tout le change dans l’invocation. Une inconnue vérifiable
est investiguée ; un détail technique interne est résolu dans l’autonomie du
mandat. Seules les décisions réellement réservées nécessitent un arbitrage.
La sélection s’arrête à une unité admissible compatible avec les priorités
impératives ; le détail du catalogue n’est pas un préalable au codage. Après
adoption, poursuivre toutes les unités accessibles, utiliser les bancs déjà
autorisés et réutiliser les preuves valides. Avant pause ou arrêt pour dépendance,
présenter le bilan argumenté de l’[obligation de réalisation](CISM.md#obligation-de-réalisation-et-justification-dune-interruption),
avec impossibilité actuelle, alternatives examinées et décision développeur.

## Référentiel du contrat de l'agent de codage piloté

`ACSP.md` est la source du cadrage codeur, résolue par l'entrée `ACSP` de cet
index depuis DEVOPS.md du projet cible. Les clauses de délégation OpenSpec
sont validées dans le cadrage initial ; l'accord couvre les écritures prévues
sans validation intermédiaire supplémentaire sous mandat autonome qualifié.
Une copie locale chez un consommateur ne devient pas le référentiel du prompt.
Les règles générales restent dans AGENTS.md et le protocole technique dans CAB.
