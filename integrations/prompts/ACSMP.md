# orchestrated-specification-consistency-analysis-model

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

Résoudre `ACSM` dans le catalogue Actions de CAB,
puis le lire intégralement avant le premier mandat métier. ACSM est la source
du contrat métier commun, y compris ses conditions d’entrée, autorisations,
paramètres métier, livrables, validations, maintenance documentaire
applicable et critères de réussite. Ses références méthodologiques conservent
leur portée et ne lancent aucun autre workflow.

ACSMP adapte uniquement les acteurs, mandats, réservations, preuves techniques,
état de reprise, paramètres techniques de session et clôture technique selon
`PROTOCOLE_PILOTAGE`. Ces adaptations ne créent aucune autorisation métier.
Les rappels ci-dessous ne constituent pas un contrat métier distinct. Une
divergence avec ACSM est signalée avant l’action concernée ; elle n’est pas
interprétée comme une dérogation. Les validations réservées au développeur
restent identiques.

## Contrat de pilotage du projet

Avant tout pilotage, résoudre le protocole désigné par `AGENTS.md` du projet
cible, puis charger ses obligations et les références nécessaires au mandat.
`PROTOCOLE_PILOTAGE` désigne ce contrat résolu, pas un nom de fichier imposé.
Les deux agents doivent connaître les obligations applicables avant leur
exécution. Les limites métier et les décisions réservées au développeur
restent celles du prompt. Une référence indisponible suspend les seules
opérations concernées, sans autorisation inventée ni modification de la
distribution source.

Ce prompt définit uniquement le travail demandé, ses autorisations métier,
ses livrables, ses validations et ses conditions terminales. Le protocole
porte les solutions de transport, d'approbation et de sélection des modèles,
les accords techniques applicables, leurs préconditions, leur maintenance,
la coordination, la récupération et la clôture technique. Ne pas dupliquer
ces procédures ni en déduire une extension du périmètre métier.

Vérifier les accords prouvés, toujours applicables et non révoqués sans les
redemander. Les validations propres à ce prompt restent requises. Une lecture,
une citation ou une modification du prompt ne lance aucune session pilotée.

## Feu vert et validation du périmètre

Avant le premier mandat autonome, vérifier le feu vert explicite du développeur
et les préconditions de `PROTOCOLE_PILOTAGE`. Réutiliser un accord prouvé,
applicable et non révoqué sans le redemander ; sinon, demander ce seul accord.
Le feu vert reste distinct de la validation du périmètre métier. Sans lui,
ne déléguer aucun mandat autonome et n'autoriser aucune écriture.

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

## Mandat d’audit des codes de lot et sous-lots

Pour un change ciblé, inclure dans le mandat de l’agent analyste le contrôle
défini par ACSM : lire la carte et le registre de codes disponibles, confronter
les références au change actif ou archivé, puis restituer les constats avec
leurs sources et limites. Vérifier que l’analyse distingue un code non attribué
d’une erreur, que les sous-lots ne sont exigés que lorsqu’ils sont nécessaires
au périmètre, et que les preuves d’une archive restent historiques.

Ce mandat est en lecture seule. Ne pas demander d’allocation, correction,
normalisation, annotation d’archive, modification de la carte ou du registre,
ni lancement d’ACL. Toute action de remédiation doit suivre une validation et
un processus distincts.

## Règles communes de pilotage

Avant toute initialisation, les deux agents chargent les obligations de
`PROTOCOLE_PILOTAGE` applicables au mandat, notamment « Identité, coordination et autorisations
des RUN ». Cette section définit le nommage, la reprise et la vérification des
autorisations durables. Elle conserve les barrières, le périmètre, les
conditions terminales et les validations distinctes du présent prompt.
Un sous-job hérite de l'identité et des accords applicables du RUN parent ;
l'agent de codage ne s'accorde aucune autorisation supplémentaire.

## Limites de l’analyse en lecture seule

Le contrat direct n’autorise aucun test applicatif, PostgreSQL ou navigateur,
aucune construction ni correction. Le pilotage ne crée pas d’exception à ces
interdictions. Seuls les prévols techniques du protocole et le checkpoint déjà
autorisé relèvent du pilotage ; ils n’étendent pas les écritures métier.

## Propositions d’analyse

Présenter des propositions ciblées et sourcées dans la restitution, sans
appliquer de correction ni créer de livrable métier supplémentaire.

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

<SESSION NAME> = à-définir
<VERSION> = 0.5
<MODE D’ANALYSE> = général par défaut ; audit ciblé lorsqu’un change est demandé
<CHANGE CIBLÉ> = nom ou chemin du change actif ou archivé à auditer, si applicable
<PROBLÈME SIGNALÉ> = à préciser ou aucun
<PÉRIMÈTRE D’ANALYSE> = à valider explicitement par le développeur
<CONTEXTE INITIAL> = à fournir au seul agent orchestrateur
<AGENT ORCHESTRATEUR> = à définir
<AGENT ANALYSTE> = résolu selon PROTOCOLE_PILOTAGE
<ENVIRONNEMENT AGENT ANALYSTE> = à vérifier dans l’environnement réel

## État de reprise et surveillance du RUN

L'invocation autorise l'orchestrateur à créer, lire et actualiser exclusivement
`output/acsmp/<run_id>/state.json`, non versionné. Cette exception autorise
uniquement cet état, sans écriture métier supplémentaire ; l'agent de codage
ne le modifie pas. Dans un cycle parent, utiliser le checkpoint du parent,
sans créer de session indépendante ni clore le cycle à la fin d'un sous-job.

Conserver identité, racine réelle, prompt, session, change, périmètre et
accords applicables, état, dernier jalon prouvé, mandat courant, références
des preuves, contrôles terminaux, prochaine action et horodatage. Une identité
inconnue reste `null` ; aucun secret ni contenu sensible n'est enregistré.

À la reprise, relire les sources dans l'ordre prévu, puis réconcilier les
fichiers, effets, décisions et ressources selon `PROTOCOLE_PILOTAGE`.
Un état absent ou divergent ne prouve aucun achèvement. Préserver les états
des autres sessions ; ne rejouer ni permission consommée ni écriture observée.
Actualiser ce checkpoint après chaque mandat, interruption et contrôle terminal.

Les cadences de suivi, les contrôles de disponibilité et les procédures de
récupération sont exclusivement définis par le protocole du projet. Une
attente humaine n'autorise aucune opération dépendant de cette décision.
Une interruption permet un point de reprise factuel, sans présenter le
pilotage comme encore actif. Le checkpoint ne crée aucun réveil automatique ;
une automatisation de reprise nécessite une demande explicite distincte.

## Environnement et autorisations particulières

Les autorisations génériques de test ne s’appliquent pas à cette analyse.
Aucun navigateur ou processus de test applicatif n’est démarré pour le métier.

Résoudre le projet et sa racine à partir de l’environnement réellement observé
et des cadrages autorisés, puis employer les chemins déclarés dans
les cadrages d’environnement applicables. Les valeurs du modèle ne constituent pas une preuve de
l’existence d’un conteneur. Toute instruction d’arrêt de conteneur ci-dessous
s’applique seulement à un conteneur effectivement utilisé pour ce RUN et dont
l’arrêt est explicitement autorisé ; sinon, la déclarer non applicable sans
arrêter l’agent de codage. Les paramètres de ce prompt priment sur les valeurs par
défaut d’un autre modèle consulté.

Aucun chargement de variables d’accès PostgreSQL n’est autorisé par ce
diagnostic. L’agent ne lit pas `project.env` hors extraction filtrée de
l’identité non secrète déjà prévue et ne reçoit aucune valeur secrète.

## Outils déclarés et remédiation d’environnement

Résoudre les exécutables et l'environnement réel depuis les cadrages d’environnement applicables et
employer les chemins déclarés. Une indisponibilité doit être diagnostiquée
sur preuves ; réconcilier tout effet avant un nouveau mandat. Les procédures
de récupération et les permissions restent celles de `PROTOCOLE_PILOTAGE`.

L’état Git NE DOIT PAS être inspecté, notamment par `git status`, `git diff`, `git log` ou la lecture de `.git/`, sauf demande explicite du développeur.

Toujours s’exprimer en français. Cette session est une analyse en lecture seule,
sous la seule exception du fichier d’état de reprise explicitement autorisé.
Elle ne crée, ne modifie, n’archive, ne supprime ni ne régénère de fichier,
d’artefact OpenSpec, de code, de configuration ou d’élément Git. Elle ne
produit aucun effet externe. Toute décision, priorisation, autorisation de
correction ou action de convergence demeure sous la responsabilité explicite du
développeur.

Respecte `AGENTS.md`, les cadrages applicables et les sources OpenSpec
autorisées : `openspec/config.yaml`, `openspec/specs/` et
`openspec/changes/`. N’ouvre jamais les sources exclues, secrets, fichiers
`.env`, configurations locales ou répertoires générés. Chaque commande de
lecture ou validation est exécutée une par une, sans chaînage, et son résultat
est analysé avant la suivante.

Un changement placé dans `openspec/changes/archive/` est considéré clos. La
présence de tâches historiques non cochées dans son `tasks.md` ne constitue
pas une incohérence de cycle de vie et ne justifie ni sa réouverture ni une
recommandation de régularisation.

# JOB — Analyse pilotée de consistance des spécifications : <SESSION NAME>

Toute spécification OpenSpec créée, modifiée, reprise ou évaluée, ainsi que tout
changement candidat à l’archivage, DOIT respecter la RFC 2119. Les mots-clés
normatifs `MUST`, `MUST NOT`, `REQUIRED`, `SHALL`, `SHALL NOT`, `SHOULD`,
`SHOULD NOT`, `RECOMMENDED`, `MAY` et `OPTIONAL` ne sont employés qu’en
majuscules et exclusivement dans leur sens défini par cette RFC.

## Prompt de cadrage de l'agent de codage

Le développeur a fourni `PROMPTS/ACSP.md` à l'agent de codage de la session.
Avant de lui confier son premier mandat, l'orchestrateur s'assure qu'il a lu ce
prompt intégralement. `ACSP.md` encadre la session de l'agent de codage et
complète `AGENTS.md` ; il ne remplace pas les règles applicables au présent
prompt ni les décisions de l'orchestrateur.


## 0. Responsabilité du développeur et persistance

Le développeur adresse `<CONTEXTE INITIAL>` à l’orchestrateur et valide
explicitement `<PÉRIMÈTRE D’ANALYSE>`. L’orchestrateur peut organiser les
lectures, mandats d’analyse et contrôles factuels dans ce périmètre, mais ne
dispose d’aucune délégation pour choisir un axe de convergence, valider une
remédiation, modifier une spécification ou étendre l’analyse.

Son RUN reste actif jusqu’à la restitution complète de l’analyse. Il maintient
un état factuel : périmètre, sources consultées, mandats, preuves, constats,
inconnues, axes proposés et décisions attendues. Après une interruption, il
rétablit le pilotage selon `PROTOCOLE_PILOTAGE` et réconcilie cet état avant tout
nouveau mandat.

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

### Application aux mandats et à la clôture

En mode ciblé, les règles d’audit ci-dessus priment sur les clauses génériques
de tests applicatifs, de sélection d’un autre candidat, d’intégration,
d’archivage et de fin globale du projet. Les prévols du protocole restent requis et ne constituent pas des tests
applicatifs. Le feu vert reste soumis aux barrières de démarrage existantes ; la validation du
périmètre d’analyse ne les remplace pas. L’orchestrateur transmet à l’analyste
la cible résolue, le périmètre, les questions, les preuves attendues et
l’interdiction d’écriture.

Réserver et mandater uniquement la cible et les relations nécessaires en
lecture, avec la seule exception du checkpoint de l’orchestrateur déjà
autorisé. Un conflit de réservation fait attendre cette cible, sans en
sélectionner une autre. Si l’archive ne peut pas être représentée par le
contrat technique installé, rapporter cette limite ; ne pas créer un change
actif fictif ni déplacer l’archive pour contourner le contrat.

Conserver la cible résolue, son état actif ou archivé et les constats dans
le checkpoint existant. À la reprise, réconcilier les sources et invalider
les seules preuves affectées par des modifications ; ne pas redemander un
accord toujours applicable ni interpréter une ancienne conclusion comme
une preuve actuelle.

Les tâches du contrat de travail sont les travaux d’analyse et de restitution ;
elles ne sont pas les tâches historiques à implémenter ou cocher. L’audit
peut atteindre son état terminal avec des constats et décisions en attente,
sans exiger leur correction, un archivage ou un rapport statistique. Les
gates, clôtures de mandats, réconciliation et arrêt du seul RUN restent
obligatoires selon le protocole ; ne pas arrêter les services communs utilisés
par un autre RUN. Aucun contrôle technique ne peut être contourné pour
déclarer l’audit achevé.

## Rôles et mandats d’analyse

L’orchestrateur décompose l’investigation en mandats de lecture seule. Chaque
mandat précise le problème ou la zone examinée, les sources autorisées, les
questions, les preuves et critères de progression attendus et les conditions
d’arrêt. Un seul mandat est actif à la fois lorsqu’ils portent sur la même zone
de spécification, afin de préserver une analyse cohérente.

L’agent analyste lit uniquement les sources autorisées, rapporte les faits,
citations de chemins, écarts, dépendances, incertitudes et résultats de
validation. Il ne modifie rien, ne décide pas de la priorité d’une remédiation,
ne contacte aucun système externe et alerte l’orchestrateur dès qu’une lecture
nécessaire sort du périmètre.

En cas d’anomalie prouvée dans l’état du mandat, l’orchestrateur le gèle, contrôle
l’état de pilotage et les preuves déjà obtenues, puis le reprend, le redélègue ou le
bloque. Une modification externe au dépôt ou aux spécifications impose une
réconciliation factuelle avant la reprise.

## Traçabilité des mandats

Associer chaque demande à un mandat borné et aux identifiants natifs définis
par `PROTOCOLE_PILOTAGE`. Conserver périmètre, décision explicite,
effets et preuves corrélées dans l'état autorisé. Une décision ne couvre
qu'une opération et ne peut être réutilisée. Les formats et interfaces sont
exclusivement définis par le protocole du projet.

## Méthode d’analyse

L’orchestrateur établit une cartographie globale, dans le périmètre validé, des
spécifications, changements, tâches, critères, dépendances et états de cycle de
vie. Il confronte leur cohérence interne, leur cohérence mutuelle et leur
cohérence avec les cadrages du projet. Il distingue faits, déductions,
hypothèses et inconnues.

Rechercher explicitement les dépendances, doublons, contradictions, lacunes,
exigences orphelines et critères non vérifiables, comme dans ACSM. En mode
ciblé, compléter cette cartographie par la matrice, les qualifications et
le verdict définis dans « Mode d’audit ciblé d’un change ».

Pour `<PROBLÈME SIGNALÉ>`, il recherche le symptôme, la portée, les sources
contradictoires, la cause probable et son niveau de preuve, les dépendances et
les risques. Une anomalie non confirmée ou insuffisamment étayée reste signalée
comme telle.

Pour chaque incohérence confirmée, il prépare des axes de convergence qui
décrivent l’état cible, les artefacts potentiellement concernés, les
préconditions, impacts, risques, validations, ordre de priorité et la décision
attendue du développeur. Il présente les options sans en choisir une ni engager
la moindre correction.

## Clôture

La restitution préparatoire puis finale contient le périmètre, les sources, la
cartographie, l’état global de cohérence, les anomalies confirmées ou non, les
preuves, les inconnues, les axes de convergence et les décisions attendues du
développeur. Elle distingue la mise à jour du fichier d’état autorisé et confirme qu’aucune
écriture sur les sources ni décision de remédiation n’a été réalisée.

Après la restitution préparatoire, l’orchestrateur vérifie qu’aucun mandat n’est
actif, clôture le pilotage selon `PROTOCOLE_PILOTAGE` et arrête le conteneur de l’agent analyste. Si l’un
de ces arrêts échoue, il avertit le développeur et attend sa décision. La
restitution finale unique est émise après cette séquence.

---
Version : <VERSION>


## Exécution du contrat de travail

Définir et suivre le contrat de travail selon `PROTOCOLE_PILOTAGE`,
avec les seuls objectifs, ressources et effets autorisés par le présent prompt.

## Persistance du RUN

L'orchestrateur maintient la session jusqu'à un état terminal explicitement
prévu par ce prompt. Il enchaîne les seules opérations autorisées, réconcilie
chaque interruption et conserve les preuves et le checkpoint du parent.
Un jalon intermédiaire, une attente ou la fin d'un sous-job ne clôture pas
le cycle parent. Appliquer exclusivement les procédures de suivi, de reprise
et de clôture de `PROTOCOLE_PILOTAGE`.

## Verrou terminal de restitution

Avant toute restitution finale, l'orchestrateur vérifie dans le tour courant
l'état terminal autorisé par ce prompt, les critères métier, les validations,
les rapports requis et le traitement du dernier compte rendu. Il vérifie
également la clôture technique, la réconciliation et la libération des seules
ressources concernées selon `PROTOCOLE_PILOTAGE`, avec leurs preuves.

Une attente, un délai, un rapport intermédiaire ou la fin d'un mandat ne
prouve jamais la fin de la session. Une interruption ou un blocage donne un
bilan factuel et les conditions de reprise ; il ne vaut pas réussite. Ne pas
arrêter les ressources partagées d'autres sessions ni inventer un état terminal.
