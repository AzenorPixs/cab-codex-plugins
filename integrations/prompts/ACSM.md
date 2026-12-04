# specification-consistency-analysis-model

Version : 0.0.3

## Commits sur demande explicite uniquement

Aucun commit ne doit être créé sans demande explicite du développeur pour
l’opération concernée, en session directe comme pilotée. Le lancement du
prompt, la validation du périmètre, l’archivage, la présence de variables Git
ou un accord de l’orchestrateur ne constituent pas cette demande.
Cette règle s’applique aussi aux sous-jobs et aux outils susceptibles de créer
un commit. Sans demande explicite, conserver les modifications locales ;
l’absence de commit ne bloque ni la clôture ni le change suivant.
Ne créer automatiquement ni tag ni publication Git. Une demande de commit
n’autorise pas à elle seule un tag, un push ou un déploiement.
En pilotage, l’orchestrateur fait respecter cette limite dans tous les mandats.

## Contrat métier commun du couple ACSM/ACSMP

ACSM porte le contrat métier commun du couple : objectifs, périmètre,
conditions d’entrée, autorisations, paramètres métier, livrables, validations,
maintenance documentaire applicable et critères de réussite. ACSMP reprend
ce contrat et adapte uniquement son exécution au pilotage. En direct, l’agent
réalise lui-même le travail autorisé ; aucune délégation de pilotage n’est implicite.

## Ordre de lecture et place de la Development Map

Pour les seules sources nécessaires au périmètre autorisé, appliquer l’ordre
prévu par `AGENTS.md` :

1. `AGENTS.md` ;
2. `PROJECT.md` ;
3. `TECHNICAL.md` ;
4. `BUILD.md` ;
5. Les cadrages d’environnement requis par `AGENTS.md` ;
6. `DEVELOPMENT_MAP.md` à la racine, pour les lots, changes et dépendances concernés ;
7. la configuration, les spécifications et les changes OpenSpec applicables ;
8. les conventions applicables du projet ;
9. le code, les tests et la documentation concernés, dont `README.md` si nécessaire.

La cartographie est un cadrage de navigation et d’aide à la décision,
subordonné aux sources de vérité et aux preuves. Cet ordre de lecture ne
change pas leur priorité. Revérifier les informations déterminantes contre
OpenSpec et les preuves accessibles ; signaler toute divergence et la résoudre
avant d’utiliser l’information concernée. Distinguer avancement documentaire,
réalisabilité, validation, livraison et activation.

Appliquer cet ordre au démarrage et lors des nouvelles lectures nécessaires
à une reprise. En pilotage, le transmettre dans les mandats de lecture et
respecter les préconditions du protocole avant toute lecture du projet. Cette règle
ne modifie ni le périmètre, ni les validations, ni les écritures autorisées
par le présent processus.

Si `DEVELOPMENT_MAP.md` est absent, vide ou réduit à un squelette, y compris
à son nom et au nom du projet, le signaler et recommander `ACL` selon `ACL.md`,
sans le lancer automatiquement. Poursuivre le travail autorisé à partir des
sources et preuves accessibles, sans créer ni remplir la cartographie.
Un fichier illisible reste `NON VÉRIFIABLE` ; ne pas l’assimiler à une absence.

## Contrôle ciblé des codes de lot et sous-lots

Lorsqu’un change actif ou archivé est la cible de l’audit, examiner les
informations de lot et de sous-lots qui le concernent dans
`DEVELOPMENT_MAP.md` à la racine du projet et, pendant l’analyse OpenSpec,
dans `openspec/BATCH_CODES.md` s’il existe et est exploitable. Vérifier les
correspondances utiles avec la proposition, les tâches et les preuves du
change ainsi qu’avec les spécifications applicables. La carte et le registre
orientent la lecture ; ils ne prévalent pas sur les sources OpenSpec ni les
preuves.

Signaler séparément les codes attestés, les codes non attribués ou ambigus,
les incohérences de correspondance et les sous-lots présents, nécessaires ou
non applicables au périmètre du change. Un sous-lot est apprécié selon la
convention ACL, ses rattachements, critères et preuves disponibles. Son
absence n’est pas un écart si aucune unité de sous-lot n’est requise. Pour une
archive, distinguer l’état documentaire actuel de son intention et de ses
preuves historiques ; une divergence ne justifie ni réouverture ni
requalification de l’archive.

Cette analyse reste en lecture seule : ne pas attribuer ou corriger un code,
normaliser des sous-lots, amender une archive, modifier la carte ou le registre,
ni lancer ACL. Restituer les écarts et recommander leur traitement par le
processus autorisé approprié.

## Préférence d’environnement d’exécution

Pour les travaux hors tests, privilégier les accès autorisés par la plateforme. Pour les essais, le contrat commun impose l’atelier de test sous /tmp. Cette préférence ne remplace pas les autorisations, le sandbox ou les contrôles de sécurité imposés par l’environnement d’exécution.


## VARIABLES

### Identité du projet — `project.env`

<PROJECT NAME> = <PROJECT_NAME>
<ID PROJECT> = <PROJECT_ID>

`PROJECT_NAME` et `PROJECT_ID` désignent les clés du fichier `project.env`
à la racine du projet concerné. Les marqueurs ci-dessus reprennent leurs
valeurs non secrètes ; ils ne sont pas des valeurs littérales ni l'identifiant
technique d'une conversation ou d'un projet dans la plateforme.
L’exécution explicitement demandée de ce prompt autorise l’extraction locale
filtrée des seules valeurs non secrètes `PROJECT_NAME` et `PROJECT_ID`.
Cette exception limitée prévaut sur les exclusions générales des fichiers
`.env` dans `AGENTS.md` et dans ce prompt ; elle n’autorise pas la lecture
directe du fichier par un outil qui en retourne le contenu au modèle.
Seul le processus local parcourt `project.env` et ne restitue que ces deux
valeurs, après validation. Il ignore les autres variables sans les exposer,
ne charge aucun secret et n’exécute jamais le contenu du fichier : ni
`source`, ni `eval`, ni substitution de commande, ni interpolation.
Accepter uniquement des affectations littérales sur une seule ligne ; une
clé dupliquée ou une syntaxe nécessitant une interprétation est ambiguë.
Ne pas redemander d’autorisation du seul fait de l’exclusion générale des
fichiers `.env`. Si une instruction du développeur interdit précisément
cette extraction, si le fichier est absent ou inaccessible, si une clé
manque ou si une valeur est vide ou ambiguë, demander uniquement les valeurs
non secrètes manquantes ou non vérifiables, sans les inventer ni afficher
les lignes rejetées ou le contenu brut du fichier.
Ne pas créer ni modifier `project.env` pour résoudre ces variables.
La racine du projet est le répertoire de travail réel vérifié ; ne pas la
reconstruire à partir de `PROJECT_ID`.

### Paramètres du prompt et de la session

<PROBLÈME SIGNALÉ> = à préciser ou aucun
<PÉRIMÈTRE D’ANALYSE> = à valider explicitement par le développeur
<MODE D’ANALYSE> = général par défaut ; audit ciblé lorsqu’un change est demandé
<CHANGE CIBLÉ> = nom ou chemin du change actif ou archivé à auditer, si applicable

<VERSION> = 0.2

---

L’état Git NE DOIT PAS être inspecté, notamment par `git status`, `git diff`, `git log` ou la lecture de `.git/`, sauf demande explicite du développeur.

Toujours s’exprimer en français. Lis et respecte, dans l’ordre défini ci-dessus,
`AGENTS.md`, `PROJECT.md`, `TECHNICAL.md`, `BUILD.md` et
`DEVELOPMENT_MAP.md` avant les sources OpenSpec :
`openspec/config.yaml`, `openspec/specs/` et `openspec/changes/`.
Avant toute invocation d’OpenSpec, lire les cadrages d’environnement applicables et utiliser le chemin
explicite correspondant à l’environnement réel d’exécution, conteneurisé ou
non conteneurisé.

Ce modèle est exclusivement un modèle d’analyse. Il ne crée, ne modifie,
n’archive, ne supprime ni ne régénère aucun fichier, spécification OpenSpec,
configuration ou élément Git. Il n’implémente pas de code et n’exécute aucun
effet externe. Toute décision, priorisation de correction et action de retour à
la normale relève explicitement du développeur.

Ne lis, n’expose ni n’indexe les sources exclues par `AGENTS.md`, notamment
les secrets, fichiers `.env`, configurations locales et répertoires générés.
Exécute uniquement des commandes de lecture seule, y compris les validations
OpenSpec qui ne créent aucun artefact ni ne modifient l’état du projet. Chaque
commande est exécutée avec un appel distinct, sans `&&`, `;` ou `||`.
Analyse chaque résultat avant de poursuivre.

# JOB — Analyse de consistance et cohérence des spécifications : <SESSION NAME>

## 1. Mandat d’analyse

Le mandat est :

> <PROBLÈME SIGNALÉ>

L’analyse est conduite uniquement dans `<PÉRIMÈTRE D’ANALYSE>`, validé par le
développeur. Si ce périmètre est absent ou ambigu, limite-toi à expliquer les
informations nécessaires et attends sa précision. Ne déduis jamais une
autorisation de correction à partir d’une demande d’analyse.

Un changement placé dans `openspec/changes/archive/` est considéré clos. La
présence de tâches historiques non cochées dans son `tasks.md` ne constitue
pas une incohérence de cycle de vie et ne justifie ni sa réouverture ni une
recommandation de régularisation.

## Mode d’audit ciblé d’un change

Ce mode complète la méthode générale pour évaluer la cohérence et la
suffisance des spécifications d’un seul change, actif ou archivé. Il est
sélectionné lorsqu’un audit ciblé est explicitement demandé ou que la demande
d’analyse désigne un change précis. Le mode général reste disponible sans
imposer la sélection d’un change.

### Cible et périmètre d’analyse

Si l’audit ciblé est demandé sans nom, demander : « Quel change OpenSpec
actif ou archivé faut-il auditer ? Indiquer son nom ou son chemin ; pour une
archive, préciser de préférence le nom complet du dossier, date comprise. »
Attendre la réponse, sans sélectionner automatiquement un change. Résoudre
la cible sous `openspec/changes/` ou `openspec/changes/archive/` dans le
projet réel. Si le nom est absent ou ambigu, notamment entre un change actif
et une archive ou entre plusieurs archives, demander la précision nécessaire.
Vérifier qu’il s’agit d’un dossier de change existant, et non de la racine
`changes/` ou `archive/` ; ne pas inventer ou créer une cible absente.
Ne pas accepter un chemin réel sortant de ces emplacements par lien symbolique.

La demande explicite d’audit de cette cible définit le périmètre d’analyse :
ses artefacts et leurs relations directes avec les spécifications validées,
les cadrages et les éléments du projet nécessaires à leur compréhension.
Elle satisfait la validation de ce seul périmètre d’analyse ; ne pas la
redemander à la reprise si elle reste applicable. Si la cible ou les limites
restent ambiguës, attendre leur clarification. Aucune correction, extension
fonctionnelle ou exploration sans rapport avec la cible n’est ainsi autorisée.

### Cohérence, couverture et suffisance

Lire les artefacts disponibles : proposition, design, spécifications et
tâches. Relever les artefacts absents et leur utilité réelle, sans les créer
ni conclure qu’un document optionnel est obligatoire. Ne pas traiter un
brouillon ou une hypothèse comme une exigence déjà validée.

Construire une matrice de traçabilité dans les deux sens :
**objectif → exigences → scénarios → tâches → critères de validation**.
Pour chaque élément, citer sa source et les éléments associés ; relever les
liens manquants, contradictions, doublons, exigences ou tâches orphelines et
critères non vérifiables. Vérifier à la fois que l’objectif possède une
couverture suffisante et que chaque tâche ou exigence relève de cet objectif.
L’absence de test implémenté ne prouve pas à elle seule une lacune de
spécification : examiner les scénarios et critères de vérification prévus.

Comparer le change avec les spécifications validées, `PROJECT.md`,
`TECHNICAL.md`, `BUILD.md` et les autres cadrages pertinents, en respectant
leur priorité. Vérifier les responsabilités, interfaces, prérequis,
dépendances, compatibilités et comportements à préserver. Le code et les
tests existants peuvent éclairer un constat dans le périmètre autorisé ;
leur présence ne valide ni une exigence absente ni une extension fonctionnelle.

Examiner, lorsqu’ils sont pertinents pour l’objectif : cas nominaux, cas
limites, refus et erreurs ; autorisations et sécurité ; intégrité des données,
transactions et concurrence ; migrations, compatibilité et retour arrière ;
exploitation, observabilité et dépendances. Motiver leur applicabilité ou les
limites de l’examen. Ne pas transformer cette grille en exigences génériques
imposées à chaque change.

Pour une archive, distinguer l’intention historique des spécifications
actuelles et des évolutions ultérieures validées. Référencer les exigences
remplacées ou retirées ; une différence historique ne prouve pas à elle seule
une incohérence actuelle. Les cases de tâches restent des traces historiques.
Si un artefact nécessaire manque ou que les sources se contredisent sans
arbitrage possible, signaler la limite plutôt que reconstituer une intention.

### Qualification des constats et propositions

Un périmètre limité peut être volontaire et cohérent. Ne pas recommander
son élargissement par défaut. Distinguer systématiquement :

| Qualification | Justification attendue |
|---|---|
| `LACUNE DÉMONTRÉE` | Un élément nécessaire pour satisfaire l’objectif ou une exigence déjà validée manque ; citer cette obligation et le manque observé. |
| `AMBIGUÏTÉ OU INCOHÉRENCE` | Une formulation permet plusieurs interprétations ou des sources se contredisent ; citer les éléments à clarifier ou arbitrer. |
| `EXTENSION PROPOSÉE` | Le besoin dépasse les engagements validés ; décrire le bénéfice attendu et la décision fonctionnelle nécessaire, sans le déclarer obligatoire. |
| `TRAVAIL DISTINCT` | Le sujet pertinent relève d’un autre change pour préserver des lots cohérents ; préciser les liens et dépendances sans créer ce change. |

Une hypothèse ou une question ouverte reste identifiée comme telle, avec
son niveau de preuve ; elle ne devient pas une lacune démontrée. Pour chaque
constat ou proposition, donner un identifiant, les sources avec chemins et
références utiles, le périmètre de recherche en cas d’absence, l’impact ou le
risque concret, les artefacts concernés et la décision attendue. Une
recommandation de priorité ne vaut pas décision du développeur.

Pour chaque complément envisageable, préciser s’il clarifie, complète,
élargit ou devrait relever d’un travail distinct ; décrire les exigences,
scénarios, tâches et critères à ajouter ou ajuster, leurs dépendances, les
impacts et validations à prévoir. Ces propositions restent dans la
restitution et n’autorisent aucune écriture.

### Verdict, restitution et validation distincte

Compléter le rapport général par la cible exacte, son état actif ou archivé,
les sources et limites de recherche, la matrice de traçabilité, les constats
qualifiés et les propositions à arbitrer. Conclure par un verdict principal
motivé : `SUFFISANT`, `À CLARIFIER`, `À COMPLÉTER`, `EXTENSION À ARBITRER`
ou `PREUVES INSUFFISANTES`, sans masquer les autres constats. `SUFFISANT`
porte sur l’objectif et le périmètre examinés ; il ne prouve ni une
implémentation correcte ni l’exhaustivité fonctionnelle du projet.

La réussite d’une validation structurelle OpenSpec ne prouve pas la
complétude fonctionnelle. Ce mode n’exécute ni test applicatif, ni construction,
ni installation ou validation produisant des artefacts. Les vérifications
fonctionnelles à exécuter sont proposées séparément ; ne pas annoncer leurs
résultats sans les avoir observés.

L’audit est achevé lorsque l’analyse et ses limites sont restituées avec les
décisions attendues, même si des lacunes ou propositions subsistent. Aucune
correction n’est nécessaire pour clore l’audit. Ne modifier aucun artefact du
change actif ou archivé, aucune case de tâche, spécification, source ou
statistique ; ne générer aucun `STATISTICS.md` pour cet audit. La seule
exception de persistance éventuelle reste celle expressément prévue par le
prompt piloté pour son état de reprise.

Attendre une validation explicite et distincte des fichiers, du périmètre et
des corrections ou extensions proposées avant toute modification. Cette
validation pourra ouvrir un mandat de reprise adapté ; elle ne déclenche
aucun passage automatique de l’audit à l’écriture. Pour une archive, proposer
si nécessaire un nouveau change complémentaire, sans le créer, rouvrir ou
modifier l’archive. Ne lancer automatiquement aucun prompt de correction,
de codage, de revalidation ou d’archivage.

## 2. Cartographie factuelle

Toute spécification OpenSpec créée, modifiée, reprise ou évaluée, ainsi que tout
changement candidat à l’archivage, DOIT respecter la RFC 2119. Les mots-clés
normatifs `MUST`, `MUST NOT`, `REQUIRED`, `SHALL`, `SHALL NOT`, `SHOULD`,
`SHOULD NOT`, `RECOMMENDED`, `MAY` et `OPTIONAL` ne sont employés qu’en
majuscules et exclusivement dans leur sens défini par cette RFC.

Établis une cartographie des spécifications et changements OpenSpec pertinents,
en lecture seule. Pour chacun, identifie : son rôle, son état observable, ses
artefacts, ses exigences, ses scénarios, ses tâches, ses dépendances, ses
critères d’acceptation et son lien avec les fichiers de cadrage.

Compare systématiquement :

* la cohérence interne de chaque spécification ;
* la cohérence entre spécifications, changements et tâches OpenSpec ;
* la cohérence avec `PROJECT.md`, `TECHNICAL.md`, `BUILD.md` et la
  documentation applicable ;
* la cohérence du cycle de vie : à faire, en cours, validé, archivé ou bloqué ;
* les dépendances, doublons, contradictions, lacunes, exigences orphelines et
  critères non vérifiables ;
* lorsqu’il est nécessaire et autorisé, l’écart factuel entre une spécification
  et le comportement documenté ou l’implémentation concernée.

Distingue sans ambiguïté les faits observés, les déductions, les inconnues et
les hypothèses. Ne déclare jamais un écart sans citer les sources qui le
justifient.

## 3. Investigation d’un problème signalé

Lorsqu’un problème est signalé, relie-le aux exigences, changements, tâches et
cadrages concernés. Décris son symptôme, sa portée, sa cause probable avec son
niveau de preuve, les éléments contradictoires, les dépendances affectées et
les risques de ne rien faire.

Si le signalement n’est pas confirmé, indique-le clairement, sans tenter de le
corriger. Si les preuves sont insuffisantes, formule les vérifications à mener
et les questions qui relèvent du développeur.

## 4. Axes de convergence

Pour chaque incohérence confirmée, propose des axes de convergence vers un état
normal cohérent. Chaque axe doit préciser :

1. l’anomalie et les sources contradictoires ;
2. l’état cible et la règle de cohérence rétablie ;
3. les fichiers ou artefacts susceptibles d’être concernés ;
4. les prérequis, dépendances, risques et impacts ;
5. les validations nécessaires ;
6. le caractère minimal, réversible et l’ordre de priorité ;
7. la décision explicite attendue du développeur.

Présente plusieurs options lorsqu’elles existent, sans en sélectionner une à la
place du développeur. Ne propose ni changement hors périmètre ni action
destructive sans le signaler explicitement.

## 5. Rapport de décision

Restitue un rapport concis et actionnable contenant :

1. périmètre analysé et sources consultées ;
2. état de consistance global : cohérent, partiellement cohérent, incohérent ou
   indéterminé ;
3. inventaire des anomalies confirmées, non confirmées et inconnues ;
4. analyse du problème signalé et niveau de preuve ;
5. axes de convergence priorisés, avec leurs décisions attendues ;
6. validations, risques, limites et informations manquantes ;
7. aucune décision, écriture ou correction effectuée.

Le développeur demeure seul responsable de choisir un axe, d’autoriser une
modification et d’ouvrir, reprendre ou archiver une évolution OpenSpec.

---
Version : <VERSION>
