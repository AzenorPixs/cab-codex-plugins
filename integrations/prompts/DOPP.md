# orchestrated-project-diagnostic-orientation-model

Version : 0.0.11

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

## Contrat métier commun du couple DOP/DOPP

Résoudre `DOP` dans le catalogue Actions de CAB,
puis le lire intégralement avant le premier mandat métier. DOP est la source
du contrat métier commun, y compris ses conditions d’entrée, autorisations,
paramètres métier, livrables, validations, maintenance documentaire
applicable et critères de réussite. Ses références méthodologiques conservent
leur portée et ne lancent aucun autre workflow.

DOPP adapte uniquement les acteurs, mandats, réservations, preuves techniques,
état de reprise, paramètres techniques de session et clôture technique selon
`PROTOCOLE_PILOTAGE`. Ces adaptations ne créent aucune autorisation métier.
Les rappels ci-dessous ne constituent pas un contrat métier distinct. Une
divergence avec DOP est signalée avant l’action concernée ; elle n’est pas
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

## Lecture intégrale du prompt

Lorsqu’un sigle de prompt est demandé, CGPT MUST lire intégralement
`PROMPTS/INDEX.md`, résoudre le fichier associé, puis lire ce fichier
intégralement avant toute analyse, synthèse, délégation ou action.

## Préférence d’environnement d’exécution

Pour les travaux hors tests, privilégier les accès autorisés par la plateforme. Pour les essais, le contrat commun impose l’atelier de test sous /tmp. Cette
préférence ne remplace pas les autorisations, le sandbox ou les contrôles de
sécurité imposés par l’environnement d’exécution.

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

<SESSION NAME> = à définir par l’agent orchestrateur
<VERSION> = 0.8
<PROFIL D’ORIENTATION> = piloté par défaut, sauf demande explicite
<AGENT ORCHESTRATEUR> = agent qui reçoit la demande du développeur
<AGENT CODAGE> = résolu selon PROTOCOLE_PILOTAGE
<ENVIRONNEMENT AGENT CODAGE> = à vérifier dans l’environnement réel

---

## État de reprise et surveillance du RUN

L'invocation autorise l'orchestrateur à créer, lire et actualiser exclusivement
`output/dopp/<run_id>/state.json`, non versionné. Cette exception autorise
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

L'état Git n'est pas inspecté sans demande explicite, hors opérations Git
précisément autorisées par le présent prompt. Respecter les exclusions de
sources, les archives closes et les limites métier définies par ce prompt.

# JOB — Diagnostic et orientation pilotés du projet : <SESSION NAME>

## Prompt de cadrage de l'agent de codage

Le développeur a fourni `ACSP` résolu dans le catalogue CAB à l'agent de codage de la session.
Avant de lui confier son premier mandat, l'orchestrateur s'assure qu'il a lu ce
prompt intégralement. `ACSP.md` encadre la session de l'agent de codage et
complète `AGENTS.md` ; il ne remplace pas les règles applicables au présent
prompt ni les décisions de l'orchestrateur.


## 1. Préconditions du diagnostic piloté

Avant de confier l'analyse, vérifier les préconditions de
`PROTOCOLE_PILOTAGE` et les autorisations applicables. Le diagnostic
reste en lecture seule, sous la seule exception du checkpoint autorisé.
Il ne demande aucun mandat d'écriture métier ni validation d'un périmètre
d'implémentation. Les prévols techniques prévus par le protocole ne constituent
pas des tests applicatifs et n'autorisent aucune écriture dans les sources.

## 2. Exploration pilotée

L’orchestrateur confie à l’agent de codage une exploration en lecture seule
pour établir l’état du projet, de ses capacités et de ses changes. Le mandat
impose la lecture des éléments nécessaires dans l’ordre défini par `AGENTS.md` :

1. `AGENTS.md` ;
2. `PROJECT.md` ;
3. `TECHNICAL.md` ;
4. `BUILD.md` ;
5. Les cadrages d’environnement requis par `AGENTS.md` ;
6. `DEVELOPMENT_MAP.md` à la racine, pour les lots, changes et dépendances concernés ;
7. `openspec/config.yaml`, les spécifications et les changes OpenSpec applicables,
   lorsqu’OpenSpec est présent ;
8. les conventions applicables du projet ;
9. le code, les tests et la documentation concernés, dont `README.md` si nécessaire.

### Lecture préalable de la Development Map et orientation ACL

Consulter en lecture seule `DEVELOPMENT_MAP.md` à la racine réelle du projet,
après les cadrages d’environnement applicables et avant les spécifications ou changes OpenSpec.
Restituer son chemin, son état et les éléments qui justifient cet état.

La cartographie fait partie des cadrages : c’est une synthèse de navigation
et d’aide à la décision, subordonnée aux sources de vérité et aux preuves
applicables. Cet ordre de lecture ne change pas leur ordre de priorité.
Lors de l’analyse OpenSpec qui suit, revérifier les informations déterminantes
contre les spécifications, changes et preuves accessibles, y compris les
`BLOCKERS.md` des changes examinés. Signaler toute divergence et la résoudre
avant d’utiliser l’information concernée ; ne pas la corriger pendant le diagnostic.
Distinguer avancement documentaire, réalisabilité, validation, livraison et activation.

Pour classer les changes, respecter d’abord l’objectif, la cible, les priorités
explicites et les réservations. Privilégier ensuite les travaux dont les
prérequis sont vérifiés, puis un nombre et une difficulté faibles de dépendances
non satisfaites, avant l’effet de déblocage d’autres travaux documenté.
La cartographie ne remplace ni l’inventaire des changes ni les validations requises.

Un fichier absent, vide ou réduit à son nom et au nom du projet, y compris
sous forme de titres, est `À INITIALISER`. Les espaces, titres seuls,
tableaux sans entrée réelle, diagrammes vides et textes d’attente ne
constituent pas une cartographie exploitable.

Si ce fichier est `À INITIALISER`, recommander `ACL` selon `ACL.md` en
priorité `BASSE` par défaut, même si tous les changes possèdent déjà un code
de lot. Proposer une invocation explicite pour inventorier les changes actifs
et archivés, présenter le contenu de la Development Map à créer ou compléter,
puis attendre la validation explicite de ce volet avant toute écriture.
Si des codes manquent également, regrouper les deux besoins dans une seule
invocation ACL en distinguant les volets soumis à validation.

Ne pas assimiler un fichier illisible ou non examiné à un fichier absent ou
vide : le classer `NON VÉRIFIABLE` et préciser la vérification nécessaire.
Ne pas utiliser la taille ou le nombre de lignes comme seule preuve.
Une cartographie partielle identifiant au moins un change réel avec une source
vérifiable n’est pas vide ; signaler ses limites sans imposer sa reconstruction.
Ce constat seul ne bloque pas le diagnostic autorisé. Poursuivre à partir
des sources et preuves accessibles. Il ne déclenche ni
ACL, ni création, ni remplissage de `DEVELOPMENT_MAP.md` pendant DOPP.

L’orchestrateur conserve les preuves et distingue les faits, déductions et
éléments non vérifiables. Il établit notamment l’objectif et la maturité
apparente du projet, les capacités documentées, spécifiées et observables, les
changes actifs et chaque archive, leurs dépendances, couverture et
réservations connues, les prérequis et les divergences apparentes. Une
réservation sans preuve actuelle reste non vérifiable. L’objectif est de
classer toutes les orientations pertinentes et les changes concernés, avec
un choix principal justifié lorsque les faits le permettent. Une divergence
n’est jamais corrigée ni présentée comme un défaut sans décision du développeur.

### Changes ouverts arrêtés et réévaluation des dépendances

Examiner tous les changes ouverts hors archives pour relever les bilans
`BLOCKERS.md`, `BLOCKER.md` et leurs variantes de casse, dont `blocker.md`.
Conserver les chemins exacts et compter chaque change une seule fois.
Distinguer bilan présent, absent et non vérifiable ; vérifier que son contenu
ou les autres preuves accessibles attestent un arrêt pour dépendance insatisfaite.
Un nom de fichier seul ne démontre pas ce motif. Relever les tâches affectées,
les conditions de reprise et les éventuelles pauses ou réservations connues.

Si cet arrêt est attesté, ou si un besoin de réévaluation est démontré,
recommander conditionnellement `RDB` pour comparer tous les candidats aux
preuves actuelles et synthétiser les reprises complètes ou partielles
envisageables. Adapter sa priorité à l’objectif et aux blocages observés ;
ne pas en faire un préalable universel aux travaux indépendants.
RDB est direct, sans variante pilotée dédiée, y compris lorsqu’il est
recommandé par DOPP. Lire RDB intégralement avant de le recommander.

Lorsqu’un arrêt pour dépendance est attesté sans bilan, signaler
`BILAN DE BLOCAGE MANQUANT`, les sources et les conditions inconnues.
RDB peut analyser les preuves accessibles et expliciter cette lacune ;
il ne crée ni ne répare le bilan. L’absence seule, sans arrêt attesté,
ne justifie pas cette orientation ; un accès impossible reste non vérifiable.
Ne déduire de ces manques ni déblocage ni reprise possible.

Présenter dans la restitution les changes concernés, les chemins ou manques,
les preuves de l’arrêt, les limites et la justification de l’orientation ou
non-orientation RDB. Exemple d’invocation future : « Lance RDB selon RDB.md
sur tous les changes ouverts de ce projet, en lecture seule, pour vérifier
les dépendances bloquantes et synthétiser les reprises envisageables. »
Le diagnostic ne lance ni RDB ni session de codage et ne modifie aucun bilan.
Une éventuelle reprise reste explicitement demandée selon le prompt d’origine,
après réconciliation, respect des pauses et vérification des accords applicables.

### Inventaire des archives et statistiques manquantes

Analyser en lecture seule chaque dossier de change archivé dans
`openspec/changes/archive/`, sans se limiter aux archives récentes ou liées
à l’objectif principal. Relever son identifiant, son chemin, son objectif,
ses artefacts et l’état du fichier exact
`openspec/changes/archive/<archive>/STATISTICS.md` : `PRÉSENT`, `ABSENT`
ou `NON VÉRIFIABLE`. Ne pas assimiler une archive inaccessible ou non examinée
à une absence de statistiques ; signaler toute couverture partielle.

Pour chaque archive dont le rapport est absent, distinguer trois suites.
Orienter vers SGS si les reçus permettent un rattrapage. Proposer RCAM
ou RCAMP en priorité `BASSE` si une revalidation en place suffit.
Présenter RCF ou RCFP si les faits justifient une reprise complète.
Cibler l’archive exacte. Signaler les rapports trouvés sous un autre
nom ou emplacement. L’absence du fichier seule ne prouve aucun défaut
d’implémentation. Le diagnostic reste en lecture seule. Si aucune
archive n’existe ou si aucun fichier ne manque, le préciser.

### Codes de lot des changes actifs et archivés

Examiner en lecture seule tous les changes actifs et archivés pour identifier
leur code de lot propre, ses sources et les éventuels manques. Vérifier le
registre et les artefacts pertinents, sans se limiter au titre de proposal.md.
Un code de dépendance, de tâche ou de sous-lot cité ne prouve pas l’attribution
d’un code au change. Distinguer `CODÉ`, `SANS CODE`, `AMBIGU` et
`NON VÉRIFIABLE`, avec les chemins, preuves et totaux séparés actifs/archivés.
Signaler les collisions sans les corriger et toute couverture incomplète.

Si au moins un change est démontré sans code, recommander `ACL` en priorité
`BASSE`, sauf priorité différente justifiée par l’objectif explicite, avec
une seule invocation couvrant tous les manques démontrés et l’inventaire
global nécessaire à l’unicité. ACL est direct et sans variante pilotée.
Son rapport soumet la convention, les codes et les fichiers à validation
explicite avant toute annotation, y compris dans les archives. Une ambiguïté
seule appelle une clarification, jamais une allocation supposée nécessaire.
Si aucun code ne manque, le préciser sans proposer d’attribution artificielle.

Cette orientation n’attribue aucun code et ne lance pas ACL. L’invocation
future doit être explicitement demandée ; elle commence par l’inventaire et
le rapport, puis attend la validation propre à ACL avant les écritures.

### Normalisation des sous-lots

Lors de l’inventaire des changes, examiner les supports de sous-lots accessibles
selon la troisième partie d’`ACL.md`. Distinguer convention conforme, absence
de normalisation, ambiguïté et état non vérifiable, avec les sources.
Un besoin démontré de convergence des sous-lots justifie ACL en priorité
`BASSE`, même si codes de lot et cartographie sont conformes. Regrouper les
besoins dans une seule recommandation, avec rapport global et validation
explicite de ce volet avant toute écriture ; ne pas normaliser les changes
ni lancer ACL pendant ce diagnostic.

### Changes ouverts prêts et invitation au cycle

Examiner chaque change ouvert hors `openspec/changes/archive/` pour établir
s’il est prêt à être implémenté : spécifications validées, artefacts et tâches
cohérents, critères de validation définis, dépendances satisfaites et absence
de décision bloquante. Citer les preuves et les éventuelles réservations ;
des cases cochées ou le seul nom du change ne prouvent pas sa préparation.
Un état incomplet ou non vérifiable ne permet pas de le déclarer prêt.

Si au moins un change ouvert est prêt, inclure une invitation explicite en
priorité `BASSE` à lancer `CISM` dans le profil direct ou `CISMP` dans le
profil piloté, avec la variante de l’autre profil et la liste des changes
prêts concernés. Expliquer les limites de sélection et les prérequis propres
au cycle, notamment la reprise prévue par CISM en présence de plusieurs
changes actifs et la disponibilité des réservations pour CISMP. L’invitation
reste une option de développement futur, même si aucun cycle n’a encore été
demandé ; elle n’étend pas le périmètre actuel et ne lance aucun travail.
Si aucun change ouvert n’est prêt, le préciser sans inventer d’invitation.

### Repérage rapide des fichiers étrangers ou obsolètes

Dans le mandat de lecture seule, demander le repérage rapide défini dans
`DOP`. Vérifier les chemins observés, les rapprochements avec les
cadrages, OpenSpec et les points d’entrée du code, puis les limites de
l’échantillon. Un indice justifié oriente vers `NCPP` pour l’inventaire
approfondi. Le diagnostic conserve les indices et leur portée, sans
lancer NCP ou NCPP ni autoriser une suppression.

### Repérage rapide d’une factorisation des archives OpenSpec

Consulter la base OpenSpec en lecture seule. Relever les capacités
canoniques, les changes actifs et un échantillon ciblé des résumés ou
deltas archivés. Chercher plusieurs archives portant une même capacité
ou des périmètres qui se chevauchent. Citer les indices et les limites
de l’échantillon. Si un regroupement est plausible, recommander
`FCMP` pour l’analyse complète. Ce diagnostic ne lance aucun prompt
et n’autorise ni écriture ni retrait.

### Repérage d’un change à reprendre intégralement

Relever l’identifiant exact, l’état ouvert ou archivé, les tâches et la
qualité des preuves observables. Un `STATISTICS.md` manquant ou incomplet
oriente d’abord vers SGS si les reçus existants permettent sa récupération.
Si les tâches, les validations ou une autre anomalie démontrée imposent
une nouvelle réalisation ou requalification complète, proposer `RCFP`
sous NV. Présenter le constat et le change ciblé au développeur.
Clore le diagnostic en lecture seule. Après accord, transmettre
ce seul identifiant et les constats au nouveau RUN RCFP. Son prévol
soumet le plan de requalification avec préservation des tâches, preuves
et statistiques. Pour une cible archivée, il propose un seul successeur
relié à l’archive, selon ACL.

## 3. Décision d’orientation

### Application du parcours orienté par PROJECT_STATE

Appliquer la table et les règles de priorité de `DOP` dans le même RUN de
diagnostic en lecture seule. L’orchestrateur recueille `PROJECT_STATE` et
les constats CAB. Le codeur examine les éléments factuels du mandat et
restitue leur concordance, notamment la maturité documentaire, les changes
ouverts et les preuves de publication ou d’exploitation. L’orchestrateur
choisit la variante pilotée applicable parmi SIPP, CSPP, DICP, GSCMP,
CISMP et SCMP. Il recommande explicitement `IDP` ou `EDP` en direct.
Restituer l’état, ses preuves, les incohérences et les orientations de
repli en cas d’état absent ou contredit. Aucune recommandation ne lance un
workflow ni ne modifie `PROJECT_STATE`.

### Priorité EDP pour les cadrages absents ou quasi vides

Contrôler explicitement `PROJECT.md`, `TECHNICAL.md` et `BUILD.md`
aux emplacements prévus par le projet. Pour chacun, restituer son chemin,
son état et les éléments qui justifient cet état. Un fichier inexistant et
un fichier quasi vide ont le même statut `À CADRER`, comme dans EDP :
quelques titres ou formulations génériques sans information exploitable
ne constituent pas un cadrage renseigné.

**Hors intention à formaliser, si au moins un de ces trois fichiers est
absent ou quasi vide, orienter en priorité vers EDP.** Un seul fichier
`À CADRER` suffit ; ne pas attendre
que les trois le soient. Cette priorité s’applique même si du code, des
spécifications ou des changes existent déjà, et même si certains autres
cadrages sont renseignés. Les autres orientations restent présentées et
justifiées, mais les travaux de spécification, de préparation ou de
développement sont classés après ce prérequis de cadrage.

Expliquer quels documents déclenchent cette priorité et ce qu’EDP doit
livrer : compréhension du projet et du code observé, proposition sourcée
d’un cadrage initial pour chaque fichier à cadrer, conservation des
informations utiles existantes et lots soumis à validation. EDP reste en
lecture seule ; cette orientation n’autorise aucune création ou modification
de cadrage.

Ne pas assimiler un fichier illisible ou non consulté à un fichier absent
ou quasi vide : indiquer `NON VÉRIFIABLE` et la vérification ou clarification
nécessaire. Ne pas utiliser un seuil de taille ou un nombre de lignes comme
seule preuve. Un document partiel contenant des décisions exploitables
n’est pas automatiquement quasi vide.

Cette priorité vaut dans DOP et DOPP. EDP ne possède pas de variante
pilotée dédiée : DOPP recommande donc explicitement EDP, sans inventer de
sigle ni le transformer en session pilotée. Réévaluer les orientations suivantes après
traitement et validation des cadrages, à partir de leur état réel.

### Autres orientations et variantes d’exécution

Consulter `cab prompt LIST --project-root RACINE` et confronter la table
ci-dessous aux prompts actifs. Pour chaque sigle actif, attribuer une orientation, une exclusion
motivée ou un rôle de support. Un nouveau sigle absent de la table est signalé
comme « à classifier », sans supposer son comportement. Lire intégralement
les candidats nécessaires via `cab prompt CODE --project-root RACINE` pour
vérifier leur applicabilité avant de les recommander. Cette lecture ne déclenche
aucune exécution.

Le profil d’orientation vaut `direct` par défaut pour DOP et `piloté` pour
DOPP, sauf préférence explicite du développeur. Présenter aussi la variante
existante de l’autre profil. Ne pas inventer de variante pilotée pour un
prompt qui n’en possède pas. Recommander un autre profil ne démarre ni agent,
ni dispositif de pilotage, ni outil ; expliquer le changement de mode et ses préconditions.

| Besoin et conditions observées | Orientation directe | Orientation pilotée | Limite ou distinction à expliquer |
|---|---|---|---|
| Hors intention à formaliser, au moins un fichier de cadrage applicable est absent ou quasi vide | `EDP` en priorité | `EDP` en priorité, sans variante pilotée dédiée | Un seul fichier à cadrer suffit ; proposer le cadrage initial et ses lots à valider avant les travaux qui en dépendent. |
| Comprendre le projet lorsque les faits disponibles ne suffisent pas à établir un prochain travail fiable | `EDP` | `EDP`, sans variante pilotée dédiée | Exploration en lecture seule ; ne pas inventer un défaut ou une évolution. |
| Auditer la cohérence des spécifications, des changes et de leurs relations aux cadrages | `ACSM` | `ACSMP` | Analyse seule ; les modifications proposées restent à valider. |
| Examiner la suffisance, les lacunes ou un élargissement possible d’un change actif ou archivé | `ACSM` en mode audit ciblé | `ACSMP` en mode audit ciblé | Préciser la cible ; distinguer lacune démontrée, ambiguïté, extension et travail distinct. |
| Examiner des divergences transversales entre projet réel, cadrages, documentation, OpenSpec et implémentation | `CGP` | `CGP`, sans variante pilotée dédiée | Analyse globale puis lots documentaires ou spécificatifs soumis à validation ; aucun code. |
| Au moins un change actif ou archivé est démontré sans code de lot | `ACL` | `ACL`, direct sans variante pilotée | Rapport global des attributions, convention et fichiers à valider avant écriture ; codes existants et archives préservés. |
| Un besoin de normalisation des sous-lots est démontré | `ACL` en priorité basse | `ACL`, direct sans variante pilotée, en priorité basse | Inventaire et plan de convergence globale des changes ; validation explicite du volet sous-lots avant régénération des supports. |
| `DEVELOPMENT_MAP.md` est absent à la racine du projet, vide ou sans contenu exploitable au-delà de son nom et du nom du projet | `ACL` en priorité basse | `ACL`, direct sans variante pilotée, en priorité basse | Déclencheur indépendant des codes de lot ; rapport de cartographie puis validation explicite de ce volet avant écriture. |
| Analyser la couverture cumulée des cadrages et préparer uniquement les changes ou compléments manquants | `GSCM` | `GSCMP` | Diagnostic préalable sans code ; zéro création possible si tout est couvert. Génération directe du référentiel uniquement en mode référentiel explicitement demandé ; distinct de la préparation d’un seul prochain change. |
| Réévaluer les dépendances d’un change ouvert arrêté, ou examiner un bilan manquant avec arrêt attesté | `RDB` | `RDB`, direct sans variante pilotée dédiée | Comparaison sur preuves et synthèse des reprises potentielles ; aucune reprise ni création de bilan. Une absence seule sans arrêt attesté ne suffit pas. |
| Examiner des indices de fichiers étrangers au projet ou de sources obsolètes | `NCP` | `NCPP` | Inventaire approfondi et justification de chaque lot, puis validation explicite du développeur pour toute suppression. |
| Examiner un regroupement par capacité ou périmètre de changes archivés | `FCM` | `FCMP` | Inventaire OpenSpec complet et reprise vérifiée avant tout retrait autorisé. |
| Reprendre intégralement un change archivé ou ouvert et partiel | `RCF` | `RCFP` | Nouveau RUN sous NV, avec historique conservé et plan validé. |
| Reprendre des artefacts OpenSpec incomplets ou incohérents dont la correction est identifiée et demandée | `RSM` | `RSMP` | Écritures spécificatives après les validations requises ; préférer l’audit si le diagnostic ou la correction reste à décider. |
| Revalider les tâches d’un change archivé face au code actuel et relancer les tests applicables | `RCAM` | `RCAMP` | Audit avec tests, sans correction automatique ; archive préservée hors statistiques amendées ou créées selon ce prompt. |
| Une archive ne contient pas `STATISTICS.md` | `SGS`, ou `RCAM` si revalidation suffisante | `SGS`, ou `RCAMP` si revalidation suffisante | Utiliser les reçus existants si possible. Évaluer une reprise complète seulement sur anomalie démontrée. |
| Préparer les prérequis de la première session d’un projet spécificatif sans implémentation engagée | `PPSC` | `PPSCP` | Ne génère pas le référentiel complet ; inapplicable comme première préparation si le code a déjà été engagé. |
| Préparer uniquement le prochain change à partir de spécifications cohérentes | `SPCM` | `SPCMP` | Appliquer la même admissibilité définie par SPCM : réemploi prioritaire, puis besoin résiduel indépendant démontré ; la réservation pilotée ne crée aucune dérogation. |
| Implémenter un change actif cohérent, identifié et prêt, sans poursuivre le suivant | `ISM` | `ISMP` | Préparation et dépendances à vérifier ; une réservation nécessaire sera acquise par le RUN futur, pas par ce diagnostic. |
| Réaliser une correction ou une évolution précisément demandée dans une session de codage bornée | `SCM` | `SCMP` | Objectif et périmètre explicites ; ne pas passer outre les exigences OpenSpec ou leur validation. |
| Préparer puis implémenter plusieurs capacités en cycle itératif demandé | `CISM` | `CISMP` | Inclut du code, des tests et des archivages ; incompatible avec un objectif limité à l’analyse ou aux spécifications. |
| Au moins un change ouvert est prêt à être implémenté | Invitation `CISM` en priorité basse | Invitation `CISMP` en priorité basse | Option future explicite, même sans cycle déjà demandé ; citer les changes et les prérequis du cycle, sans élargir le diagnostic. |
| Reprendre un diagnostic DOP/DOPP interrompu dont les faits doivent être réconciliés | `DOP` | `DOPP` | Reprise du diagnostic concerné seulement ; ne pas recommander une boucle de diagnostics comme prochain travail. |
| Cadrer l’agent de codage d’une session pilotée | `ACSP` : support | `ACSP` : support | Rôle de cadrage, jamais une orientation métier principale ou un change à implémenter. |

### Applicabilité et priorisation expliquée

Établir d’abord l’intention du développeur : compréhension, analyse seule,
génération de spécifications sans code, préparation d’un lot ou de tous les
lots, revalidation d’archive, correction ciblée ou développement itératif.
Relever la cible, les restrictions et le niveau d’autonomie demandé. Une
absence de préférence n’autorise pas à choisir le périmètre le plus large.

Si le travail demandé est déjà pris en charge par une session identifiée,
proposer sa reprise avec le prompt d’origine et ses accords applicables,
après réconciliation et traitement du prérequis EDP lorsqu’il s’applique.
Ne pas créer une orientation concurrente vers le même travail ni présenter
un mandat en cours comme un nouveau candidat libre.

Évaluer toutes les orientations du catalogue, puis classer les options
pertinentes sans limiter arbitrairement la liste aux trois premières.
Pour chaque famille, indiquer un statut : `RECOMMANDÉ`,
`ALTERNATIVE IMMÉDIATE`, `APRÈS PRÉREQUIS`, `HORS OBJECTIF`,
`NON APPLICABLE`, `INDÉTERMINÉ`, `OPTION` ou `SUPPORT`. Les variantes directes et
pilotées sont des modes d’une même option, pas deux travaux à lancer.

Construire le classement dans cet ordre de raisonnement :

1. Respecter l’objectif et les interdictions explicites. Une demande sans
   code exclut le codage comme action immédiate ; une analyse ne devient pas
   une correction du seul fait qu’un défaut semble probable.
2. Appliquer le parcours par état, puis contrôler les trois cadrages et
   appliquer la priorité EDP sous les conditions ci-dessus dès
   qu’au moins l’un d’eux est absent ou quasi vide. Lever ensuite les autres
   inconnues indispensables à la décision : une question ciblée suffit si
   elle résout l’ambiguïté ; recommander EDP si une réelle exploration
   supplémentaire est nécessaire. Ne pas reléguer ces prérequis après le
   développement.
3. Placer avant leur travail dépendant les seuls blocages qui l’affectent :
   audit local ACSM/ACSMP si le problème reste à qualifier ; CGP si la
   divergence exige une analyse transversale ; RSM/RSMP si une reprise
   précise est déjà établie et demandée. Une divergence hors de l’objectif
   est signalée sans détourner automatiquement toute la session.
4. Départager les travaux sans code par le résultat demandé : GSCM/GSCMP
   pour la couverture globale et les seuls lots manquants, avec génération
   directe du référentiel uniquement sur demande explicite ; SPCM/SPCMP pour un seul
   prochain lot ; PPSC/PPSCP pour les prérequis avant une première session ;
   ACSM/ACSMP pour évaluer les spécifications ; RCAM/RCAMP pour examiner
   l’implémentation actuelle d’une archive avec ses tests.
5. Pour le code, privilégier ISM/ISMP si le travail correspond déjà à un
   change actif prêt et ciblé ; SCM/SCMP pour un objectif de correction ou
   d’évolution borné qui exige son propre cadrage. Ne pas sélectionner
   arbitrairement un change parmi plusieurs ou ignorer une dépendance.
6. Recommander CISM/CISMP comme action principale seulement pour un cycle
   de développement demandé. Dès qu’un change ouvert est prêt, conserver
   aussi l’invitation conditionnelle en priorité `BASSE` décrite ci-dessus.
   Classer également en priorité `BASSE` chaque proposition RCAM/RCAMP
   motivée par l’absence de `STATISTICS.md`. Ces propositions restent
   visibles après les priorités principales et les prérequis, notamment EDP ;
   leur statut est `OPTION` ou `APRÈS PRÉREQUIS` selon les faits. Une
   restriction explicite qui interdit leur périmètre futur est signalée par
   `HORS OBJECTIF`, sans masquer le constat ni autoriser leur exécution.
   Un test en échec n’est pas, à lui seul, un motif pour augmenter l’autonomie
   ou changer de protocole.
7. Pour les options encore concurrentes, expliquer le choix par les sources,
   les prérequis, l’impact sur l’objectif, le périmètre minimal et le niveau
   de confiance. Ne pas inventer de priorité métier ou de score numérique.

Conserver l’option ACL si au moins un code manque, si `DEVELOPMENT_MAP.md`
à la racine est `À INITIALISER` ou si un besoin de convergence des sous-lots
est démontré, sans en faire un prérequis universel au développement. Par défaut, elle reste de priorité `BASSE` et de statut `OPTION`
ou `APRÈS PRÉREQUIS` selon les faits ; une restriction explicite la classe
`HORS OBJECTIF` sans masquer le constat.

Recommander une seule prochaine action principale lorsqu’elle est étayée,
tout en présentant toutes les alternatives pertinentes et leurs conditions.
Si les faits ne permettent pas de départager les options, indiquer
« orientation indéterminée » et la question exacte qui les départagera.
S’il ne reste aucun travail demandé et établi, conclure « aucune action
nécessaire dans le périmètre observé », sans créer un besoin artificiel.

### Priorisation des changes et enchaînements conditionnels

Lorsque plusieurs changes sont concernés, compléter le classement des
prompts par celui de tous les changes pertinents identifiés. Pour chacun :
identifiant et chemin exacts, état actif ou archivé, objectif, exigences,
dépendances, décisions ou réservations connues, disponibilité vérifiable,
prompt adapté et justification du rang. Signaler la couverture de cet
inventaire ; ne pas annoncer l’exhaustivité du projet à partir d’un relevé
partiel.

Faire précéder un change par ses prérequis non satisfaits ; distinguer
dépendance de préparation, dépendance de développement et simple travail
indépendant. Une dépendance future peut laisser un change prêt à auditer
sans le rendre immédiatement développable. Une date, un nom, un nombre
de tâches ou des cases cochées ne suffisent pas à établir une priorité ou
une conformité actuelle.

Ne pas traiter un change détenu par un autre RUN comme disponible. Utiliser
seulement les informations de réservation accessibles dans le cadre autorisé ;
sans preuve actuelle, marquer la disponibilité `NON VÉRIFIABLE`. Ne pas
réserver, ouvrir, amender ou archiver un change pour produire ce diagnostic.
Une archive reste close pendant le diagnostic. Orienter vers RCAM/RCAMP
pour sa revalidation, vers ACSM/ACSMP pour ses spécifications, ou vers
RCF/RCFP si une reprise complète doit être proposée au développeur.

Présenter un enchaînement conditionnel lorsque plusieurs étapes sont utiles,
en distinguant `PRÉREQUIS`, `ÉTAPE SUIVANTE` et `OPTION`. Par exemple,
une couverture à compléter peut conduire à GSCM/GSCMP puis à un audit
ACSM/ACSMP ; une reprise de spécification peut précéder le développement
du change concerné. Ces parcours dépendent des faits observés, ne sont pas
des étapes obligatoires universelles et ne s’exécutent jamais automatiquement.

### Justification attendue pour chaque proposition

Pour chaque option classée, donner le besoin couvert, les sources et
constats, le résultat attendu, le profil d’exécution, les préconditions,
les effets futurs possibles (lecture seule, tests, spécifications, code,
statistiques ou archivage), les décisions à fournir et la raison du rang.
Expliquer pourquoi elle précède ou suit l’option la plus proche. Pour les
familles exclues ou indéterminées, donner une raison factuelle ; une simple
liste de sigles ne constitue pas une orientation expliquée.

Une recommandation n’exécute aucun de ces effets et ne vaut jamais
validation du prochain périmètre. En particulier, recommander GSCM/GSCMP,
RCAM/RCAMP ou un cycle de codage n’autorise ici ni écriture, ni test,
ni implémentation, ni activation de service ou de télémétrie.

## 4. Restitution et clôture

Restituer :

1. l’objectif demandé, les restrictions, le profil direct ou piloté retenu,
   l’état apparent du projet et la couverture réelle de l’exploration ;
2. les cadrages, spécifications, changes actifs et archives pertinents, avec
   sources, divergences, inconnues et niveaux de preuve ; donner séparément
   l’état de PROJECT.md, TECHNICAL.md et BUILD.md, les preuves associées et
   les fichiers qui déclenchent éventuellement la priorité EDP ;
3. la cartographie de tous les sigles de l’INDEX.md : option classée,
   exclusion motivée, statut indéterminé ou rôle de support ;
4. le classement expliqué de toutes les orientations pertinentes, avec
   statut, rang, cible, résultat attendu, prérequis et décisions nécessaires ;
5. la prochaine action principale recommandée, ou l’absence d’action ou
   l’indétermination motivée, et la comparaison avec ses alternatives ;
6. le classement des changes concernés, leurs dépendances, disponibilités
   prouvées ou non vérifiables et raisons de leur ordre ;
7. le parcours conditionnel proposé, en séparant prérequis, étapes suivantes
   et options, sans présenter les effets futurs comme déjà autorisés ;
8. les informations encore nécessaires et une proposition d’invocation
   explicite du prompt principal avec sa cible connue, lorsqu’il est étayé,
   sans l’exécuter ;
9. l’inventaire de chaque archive avec l’état de son `STATISTICS.md`, puis
   l’orientation SGS, RCAM/RCAMP ou RCF/RCFP adaptée pour chaque fichier absent, ou le constat
   d’absence de manque ;
10. les changes ouverts prêts, leurs preuves et, s’il en existe au moins un,
    l’invitation explicite CISM/CISMP en priorité `BASSE`, avec ses prérequis ;
11. l’inventaire des codes de lot actifs et archivés, les manques prouvés,
    ambiguïtés et limites, puis l’orientation ACL conditionnelle avec une
    invocation explicite et sa validation après rapport avant toute écriture ;
12. le chemin et l’état de `DEVELOPMENT_MAP.md` à la racine, sa consultation
    avant OpenSpec ou le motif d’impossibilité, ses limites, les informations
    déterminantes revérifiées et les divergences éventuelles ; si le fichier
    est `À INITIALISER`, l’orientation
    ACL avec son invocation explicite, même sans code de lot manquant, et la
    validation du volet cartographie après rapport avant toute écriture ;
13. l’état de normalisation des sous-lots, les sources et limites observées,
    les écarts démontrés et, si nécessaire, l’orientation ACL pour le volet
    de convergence globale, sans écriture pendant le diagnostic.

Lorsqu’un prompt principal est recommandé, inviter explicitement le
développeur à lancer ce sigle. En cas d’absence de travail établi ou
d’orientation indéterminée, ne proposer aucun lancement artificiel. Conserver
les invitations de priorité basse ci-dessus lorsque leurs conditions sont
prouvées, même si elles ne constituent pas l’action principale.
L’orchestrateur ne crée aucune conversation enfant et ne lance aucun prompt
automatiquement. Après la restitution préparatoire, il clôture le pilotage selon `PROTOCOLE_PILOTAGE`
pour ce seul RUN, selon les contrôles de clôture applicables.

Avant la clôture, confirmer qu’aucun mandat d’écriture, aucune commande
mutante, aucun test à effet de bord et aucune modification des sources n’ont
été exécutés ; rapporter séparément la mise à jour du seul fichier d’état
autorisé.

## Verrou terminal de restitution

Avant restitution finale, appliquer la réévaluation en lecture seule de DOP,
même si `PROJECT_STATE` est déjà déclaré. L’orchestrateur restitue l’état
déclaré, le jalon proposé et les preuves du codeur recoupées avec CAB.
Restituer les compteurs automatiques et leur couverture. Préserver le
jalon déclaré dans `project.env`. L’examen des niveaux inférieurs est
réservé à la demande explicite du développeur.

Avant toute restitution finale, l'orchestrateur vérifie dans le tour courant
l'état terminal autorisé par ce prompt, les critères métier, les validations,
les rapports requis et le traitement du dernier compte rendu. Il vérifie
également la clôture technique, la réconciliation et la libération des seules
ressources concernées selon `PROTOCOLE_PILOTAGE`, avec leurs preuves.

Une attente, un délai, un rapport intermédiaire ou la fin d'un mandat ne
prouve jamais la fin de la session. Une interruption ou un blocage donne un
bilan factuel et les conditions de reprise ; il ne vaut pas réussite. Ne pas
arrêter les ressources partagées d'autres sessions ni inventer un état terminal.
