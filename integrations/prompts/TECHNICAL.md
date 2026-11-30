# TECHNICAL.md - Prompts

La coordination courante sous mandat autonome qualifié appartient au codeur.
Le parent traite les exceptions et la revue finale ; les profils historiques
gardent leur propriétaire jusqu’au transfert explicite. SESSION_COORDINATION.md
1.5 fait autorité pour cette branche, y compris sur les mentions historiques de relais.

[SESSION_COORDINATION.md](SESSION_COORDINATION.md) fixe responsabilités et
frontières métier sans commandes CAB. Le raccordement vérifie l’adaptateur
`cab-session-coordination-1` et, pour la délégation autonome,
`cab-coder-coordination-1` du protocole installé ; ACSP suit le propriétaire qualifié.

Les sept prompts de codage utilisent CAB selon
[SESSION_COORDINATION.md](SESSION_COORDINATION.md)1.6 : profils directs SCM/CISM/ISM
et profils pilotés autonomes SCMP/CISMP/ISMP/ACSP, avec rattachement vérifié avant
codage. CAB indisponible suit l’exception ; le seul agrégat global SGS reste non
bloquant. Aucun fournisseur, modèle ou compte utilisateur n’est imposé.

Sauf restriction explicite, SCM/SCMP autorisent la livraison du seul
périmètre validé et indexé par CAB pour la session. Les autres prompts exigent
une demande explicite avant commit ou livraison. La validation du périmètre
n’absorbe aucun fichier préexistant ou appartenant à un autre RUN.

## Statistiques déléguées à CAB — livraison prompts 1.0.22

Les statistiques appartiennent au service CAB installé. Les STATISTICS.md locaux
sont seuls maîtres, PostgreSQL leur projection. Le service synchronise les changes
et rapports sur édition locale et au moins quotidiennement, conserve les versions
et génère ou amende les rapports individuels et le global automatiquement.
Un change ouvert sans session de codage n’exige aucun rapport individuel.
Le LLM ne rédige ni ne calcule les statistiques et ne lance pas de moteur autonome.
Les périodes sont gérées par le codeur en autonomie ; exceptions et revue finale
seules sollicitent le parent. Les protections et effets incertains sont dans PG.

## Format et organisation

Le référentiel est constitué de fichiers Markdown en français,
encodés en UTF-8 avec des fins de ligne Unix LF.

Les prompts et INDEX.md sont actuellement placés à la racine.
Les chemins de l’index sont relatifs au dossier de prompts indiqué
dans DEVOPS.md du projet concerné.
Leur référentiel unique est le projet prompts. L’agent de codage réalise les
modifications du corpus. Le commit local et les publications Git vers les
dépôts distants configurés relèvent de l’agent de codage en session directe
et de l’agent orchestrateur en session pilotée, sans délégation à l’agent de
codage, selon les autorisations et validations applicables. Les copies des
projets consommateurs
ne sont pas modifiées directement ; toute propagation reste une opération
distinctement autorisée.

Chaque sigle de l’index identifie un fichier unique.
Les versions inscrites dans les documents décrivent leurs contrats propres.
La livraison du projet est versionnée séparément par PROJECT_VERSION via CAB ;
la livraison1.0.20 rend CAB obligatoire dans les sept prompts ; les entrées
historiques de livraison et les versions propres des contrats sont conservées.

## Résolution et paramètres

Le dossier de prompts et son index sont résolus depuis DEVOPS.md.
Le fichier sélectionné définit les paramètres, préconditions,
autorisations et conditions de terminaison de la session.

Lorsque le prompt utilise PROJECT_NAME et PROJECT_ID, leur résolution
suit l’extraction locale filtrée définie par AGENTS.md et le prompt.
Les paramètres complémentaires dépendent du processus sélectionné.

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
concerné. Dans SGS, la carte fournit uniquement le contexte du projet : elle
n’est pas une source de mesures statistiques et ne change ni les sources de
calcul, ni les exclusions du rapport.

## Modes d’exécution

Les sessions directes sont exécutées par l’agent chargé du prompt.

SCM/CISM/ISM utilisent CAB direct ; SCMP/CISMP/ISMP/ACSP utilisent CAB piloté
autonome. Pour ces quatre profils, `PROTOCOLE_PILOTAGE` nomme CAB distribué.
Les autres processus pilotés conservent la résolution via AGENTS.md, sans
fichier local imposé.
Les deux agents chargent ses obligations et les références nécessaires au
mandat, selon le profil retenu, avant le pilotage. Une référence indisponible
suspend les seules opérations concernées, sans profil ou autorisation inventés.

Les prompts définissent objectifs, autorisations métier, livrables, validations
et conditions terminales. Le protocole porte les solutions techniques,
préconditions, accords, maintenance, modèles, coordination, récupération et
clôture technique ; les prompts et leur index ne dupliquent pas ces procédures.
Les limites métier et décisions réservées au développeur restent applicables.

Les prompts restent agnostiques du projet : leurs identités, composants et
chemins d'outils sont résolus depuis les paramètres, cadrages et métadonnées
autorisés du projet cible, sans nom de projet ni chemin d'hôte imposé.

Le référentiel est le contrat CAB distribué pour les sept prompts de codage ;
les autres processus conservent le référentiel résolu via AGENTS.md.
Les copies consommatrices ne font pas autorité et ne sont pas modifiées
directement ; leur propagation requiert une autorisation distincte.
Les opérations Git locales et distantes autorisées dans chaque
référentiel sont réalisées par l’agent de codage en session directe et par
l’agent orchestrateur en session pilotée, sans délégation à l’agent de codage.
La modification du corpus ne lance aucune
propagation vers les projets consommateurs.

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

Les prompts ne fixent pas de durée maximale d’exécution. Les instructions
explicites du développeur et les limites techniques réelles restent applicables.
La clôture du seul RUN ne nécessite pas l’arrêt
des autres RUN ; l’arrêt d’une infrastructure partagée conserve ses propres
conditions techniques. Une analyse en lecture seule n’acquiert aucun droit
de test applicatif par le pilotage. Le protocole source reste seul responsable
des solutions techniques et des prévols ; il n’est ni modifié ni propagé ici.

Les préconditions et autorisations propres au prompt restent applicables.
Une lecture ou une citation d’un prompt ne déclenche pas son processus.

## Cartographie et registre dans les sessions

SCM, SCMP, ISM, ISMP, CISM, CISMP, ACSP, GSCM, GSCMP, PPSC, PPSCP,
SPCM, SPCMP, RSM, RSMP, RCAM, RCAMP et CGP portent le contrat commun
« Development Map et registre des codes de lot ». Il s’applique uniquement
aux opérations permises par leur mandat ; il ne transforme pas une préparation
ou un audit en session d’implémentation et ne lève aucune phase de lecture seule.
Ce contrat de maintenance conditionnelle complète l’ordre de lecture commun
à tous les prompts ; sa présence n’étend pas les droits des autres processus.

Lire d’abord `DEVELOPMENT_MAP.md` après `DEVOPS.md` et avant les sources
OpenSpec. Examiner ensuite `openspec/BATCH_CODES.md` lors de l’analyse OpenSpec,
lorsqu’il existe et est non vide. Lors du choix d’un change ou d’une
capacité à préparer, revérifier les faits déterminants contre OpenSpec, les
preuves et les bilans de blocage. Respecter d’abord les priorités explicites,
cibles, périmètres et réservations, puis privilégier la réalisabilité, les
prérequis actuels vérifiés avec dépendances futures exposées séparément, l’effet de
déblocage direct puis transitif, une progression validable et l’effort documenté.
Ne pas masquer de blocage ni omettre un `BLOCKERS.md` requis.

Après création autorisée d’un change, modification autorisée d’un change
existant ou d’une spécification affectant le périmètre, les tâches prévues,
la couverture documentaire ou les dépendances, tâche validée sur preuves puis
cochée, ou archivage autorisé réussi, comparer chaque document existant et
exploitable à l’état réel. Effectuer aussi cette comparaison après constat ou
résolution d’un blocage sur preuves (dont un `BLOCKERS.md` autorisé), mise en
place autorisée et vérifiée d’un prérequis modifiant la réalisabilité, ou
nouvelle preuve de revalidation ou invalidation d’une preuve affectant une
information actuelle de validation, de disponibilité ou de réalisabilité.
Amender chaque fichier si et seulement si son contenu est affecté ; le registre
ne change pas pour une simple coche ou un blocage sans effet sur ses données.
Référencer les preuves datées, distinguer état documentaire, validation actuelle,
livraison et activation, et préserver les états et preuves historiques.
Une preuve positive ne prouve que ses critères vérifiés, sans nouvelle livraison
ni modification des cases d’une archive. Un constat en lecture seule reste dans
la restitution et n’autorise ni écriture ni passage automatique à la correction.
Conserver les codes ; pour un change concerné sans code, utiliser une entrée
provisoire « code non attribué » avec son identifiant technique et sa source,
séparée des correspondances vérifiées du registre. Le diagramme porte ce même
repère technique et un style distinct ; il ne s’agit ni d’un code de lot ni
d’une réservation. Après attribution validée par ACL, remplacer le repère par
le code attesté et actualiser les liens sans doublon. Recommander ACL pour
toute attribution restante, sans revendiquer la couverture complète des codes.
Après chacun de ces événements, vérifier les amendements avant l’unité métier
suivante ou la restitution finale. Les mandats documentaires distincts peuvent
se succéder pour traiter ce delta avant l’unité métier suivante. Pour une
clôture de blocage, traiter le delta avant libération des ressources nécessaires.
Si une autorisation manque, qu’un gel demeure ou qu’une écriture sûre est
impossible, consigner les amendements en attente et leurs motifs dans les seules
sorties déjà autorisées, sans déclarer la maintenance réussie ni rouvrir
automatiquement une session clôturée. Après archivage, vérifier aussi les
amendements avant le commit local ou les publications prévus.
Cette vérification ne transforme pas un blocage en clôture réussie. Aucun
réarchivage ne sert à réparer un échec d’amendement documentaire.

Vérifier chaque fichier séparément : s’il est absent ou vide, signaler dans
le suivi de la conversation d’exécuter ultérieurement ACL pour générer ou
compléter les deux documents ; ne pas créer ou remplir ce fichier ni lancer
ACL automatiquement. L’absence seule ne bloque pas le travail autorisé.
Un fichier illisible ou incohérent exige un diagnostic, sans écrasement.
Un squelette sans données exploitables (titres seuls, tableaux sans entrée
réelle, diagrammes vides ou textes d’attente) reste non initialisé : recommander
ACL, sans le remplir. Un document exploitable mais incomplet contient au moins
une entrée identifiant un change réel avec une source vérifiable ; seuls les
amendements nécessaires aux entrées affectées sont permis, sans complétion ou
reconstruction globale. Une anomalie localisée laisse utilisables les autres
entrées vérifiées. L’absence d’un change dans un document incomplet ne prouve
ni sa réalisation ni l’absence de dépendance.

Traiter les deux fichiers indépendamment, limiter les contrôles croisés aux
données accessibles et signaler la couverture partielle si l’un est inutilisable.
Les limites documentaires seules ne bloquent pas le travail autorisé sur preuves.
La maintenance relève de l’autorisation propre au prompt, sans réappliquer le
rapport et la validation d’ACL ; ses décisions préalables restent requises.
Lors de l’exécution d’ACL, toute écriture, y compris du registre, exige la
validation explicite du volet concerné après rapport.
En pilotage, l’agent de codage écrit sous mandats unitaires distincts par
fichier après validation explicite de l’orchestrateur ; les ressources partagées
sont réservées et les écritures sérialisées. Sans modification nécessaire,
aucune réécriture, même de date. Restituer les amendements, non-modifications
motivées, avis ACL, contrôles et limites.

## Cycle des implémentations

SCM, ISM et CISM en mode direct, SCMP, ISMP et CISMP en mode piloté,
ainsi que le cadrage ACSP, imposent le regroupement des tâches liées en lots
cohérents lorsqu'une validation commune est utile, même si elles sont testables
séparément. Identifier leurs liens, dépendances et critères avant réalisation ;
traiter seule une tâche sans lien utile et laisser hors du lot réalisable toute
tâche bloquée. Réaliser, contrôler, corriger et recontrôler chaque unité, puis
valider sur preuves et cocher chaque tâche selon ses critères avant la suivante.
Les contrôles locaux ne sont pas reportés à la fin du change.

Une validation globale finale de l'état courant reste obligatoire après les
unités de réalisation et avant archivage ou clôture réussie. Les tâches de
validation finale restent ouvertes jusqu'à son exécution réussie ; elles ne
conditionnent pas son lancement. Toute modification ou correction susceptible
d'invalider une preuve, locale ou finale, entraîne son réexamen, la remise en
attente des tâches concernées et les contrôles locaux et globaux affectés.
L'agent direct applique ces validations dans son autonomie ; en pilotage,
l'agent de codage réalise et fournit les preuves, puis l'orchestrateur valide
explicitement avant la coche. Les mandats restent unitaires.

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

## Git sur demande explicite

Appliquer le contrat Git de [SESSION_COORDINATION.md](SESSION_COORDINATION.md).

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

## Données et preuves

Les entrées sont les instructions du développeur et les sources
autorisées du projet concerné.

Les sorties, checkpoints, rapports et modifications possibles sont définis
par chaque prompt. Les faits observés, décisions, résultats exécutés
et éléments non vérifiables restent distingués.

Les exclusions de sources, la protection des secrets et les limites
d’écriture sont définies par AGENTS.md et les contrats applicables.

## OpenSpec et compatibilité

OpenSpec est initialisé avec le schéma spec-driven. Le référentiel du corpus
comprend les spécifications `openspec/specs/coding-session-git/spec.md`
(commits sur demande explicite hors SCM/SCMP ; commit et livraison CI/CD
inclus dans SCM/SCMP par CAB) et
`openspec/specs/orchestrated-pllm-session/spec.md` (indépendance des prompts pilotés et
autorité du protocole technique de template).

DEVOPS.md décrit l’environnement observé. Les versions minimales
supportées et une matrice de compatibilité des intégrations ne sont
pas encore établies.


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
et conditions de réévaluation. En pilotage, l'orchestrateur valide la décision
proposée par le codeur. Les critères, permissions et décisions réservées sont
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

## Efficacité du couple SCM/SCMP

Le contrat canonique est [Exécution efficace et réutilisation des preuves](SCM.md#exécution-efficace-et-réutilisation-des-preuves).
Les sources et preuves déjà chargées sont réutilisées seulement tant que leurs
entrées, environnement, fraîcheur et admissibilité restent vérifiés. La revue
globale finale reste explicite et exécute les compléments nécessaires. Les reçus
natifs sont collectés dès les essais ; aucun audit de justification ne remplace
leur exécution. Publication, activation et clôture conservent leurs gardes.
Cette précision documentaire ne lance ni CI/CD ni changement de version.
