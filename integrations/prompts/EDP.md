# project-explore

Version : 0.0.6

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

<SESSION NAME> = project-explore
<VERSION> = 0.4

## PROJET

Le projet <PROJECT NAME> se trouve à la racine du répertoire de travail
réel vérifié, conformément à la section `VARIABLES`.

Le chemin du binaire OpenSpec est à résoudre depuis les cadrages d’environnement applicables du projet
cible pour l'environnement réel ; ne pas imposer un chemin propre à un hôte.

Respecte les permissions, le bac à sable et les règles applicables à ton
environnement d’exécution. Cette session est strictement en lecture seule.

Les seuls diagnostics autorisés sont ceux qui n'écrivent aucun fichier et ne
contactent aucun service externe. Tu peux notamment consulter les sources
autorisées et, lorsqu'un dépôt Git est présent, relever son état avec les
commandes Git de lecture seule appropriées. Ne lance ni test, ni construction,
ni installation, ni commande réseau, ni commande susceptible de créer des
artefacts.

# JOB

# Session d’exploration — <PROJECT NAME>

Nous allons initier une session d’exploration du projet **<PROJECT NAME>**.

## Objectif

L’objectif de cette session est de prendre connaissance du projet dans son état actuel, d’en comprendre le but, le périmètre, l’organisation et les capacités, sans présumer de son architecture, de ses choix techniques, de son niveau de maturité ni des évolutions à lui apporter.

Cette phase est une phase d’**observation et de compréhension**.

Après l’exploration, évalue si les fichiers de cadrage `PROJECT.md`,
`TECHNICAL.md` et `BUILD.md` sont nécessaires, présents et suffisamment
complets au regard du projet compris. Propose la création ou l’amendement
d’un ou plusieurs de ces fichiers si et seulement si l’analyse établit qu’au
moins l’un est absent ou manque d’informations importantes et étayées pour
cadrer le projet. Si tous les cadrages applicables contiennent ces informations,
ne propose aucune création ni aucun amendement et motive brièvement ce constat.
Signale les contradictions entre sources établies et oriente leur résolution
vers `CGP` ; ne propose pas dans EDP de lot visant à les réconcilier. Une
demande explicite d’observation seule exclut les propositions. Aucun cadrage
proposé ne devient une décision validée du seul fait qu’il décrit une
implémentation existante.

## 1. Prise de connaissance

Avant toute exploration approfondie, prends connaissance des éléments disponibles dans le projet.

Consulte les documents nécessaires dans l’ordre défini par AGENTS.md. Pour
<PROJECT NAME>, cet ordre est :

* AGENTS.md
* PROJECT.md
* TECHNICAL.md
* BUILD.md
* Les cadrages d’environnement applicables, lorsqu’ils existent
* DEVELOPMENT_MAP.md à la racine, pour les lots, changes et dépendances concernés
* la configuration OpenSpec, les spécifications et les changes pertinents
* les conventions applicables
* le code, les tests et la documentation concernés.

La présente session autorise explicitement une exploration globale et
systématique du projet afin d'en comprendre les éléments déjà décrits. Cette
autorisation déroge, pour cette session uniquement, à la limitation habituelle
des lectures ciblées d'AGENTS.md. Respecte néanmoins les exclusions de
sources définies par AGENTS.md, en particulier celles qui protègent les
secrets, les configurations locales et les répertoires générés.

L’absence d’un des fichiers mentionnés ci-dessus ne constitue pas en elle-même
une anomalie.

Lorsque Git est disponible, relève dès le début de l'exploration la révision
courante et l'état apparent de l'arbre de travail, sans lire directement le
répertoire .git. Ces informations situent le rapport ; elles ne constituent
pas une évaluation de la qualité des modifications locales.

## 2. Spécifications et conventions

Si le projet utilise OpenSpec :

* examine les spécifications existantes ;
* identifie leur organisation ;
* analyse les conventions de rédaction effectivement utilisées ;
* identifie la manière dont les capacités et exigences sont structurées.

Ne suppose pas qu’une convention externe ou générique prévaut sur les
conventions effectivement observées dans le projet.

## 3. Exploration globale

Explore ensuite globalement le projet afin d’identifier, à partir des éléments
réellement présents :

* son objectif principal ;
* son périmètre apparent ;
* ses principales capacités ;
* ses composants ou ensembles fonctionnels ;
* son organisation générale ;
* les technologies et dépendances structurantes lorsqu’elles sont
  identifiables ;
* les mécanismes de construction, d’exécution ou de déploiement lorsqu’ils
  existent ;
* les relations importantes entre les différentes parties du projet ;
* son état apparent d’avancement lorsque celui-ci peut être établi
  objectivement.

Identifie également, lorsqu'ils sont présents :

* les interfaces et contrats publics : commandes, API, fichiers de
  configuration, variables, formats d'entrée et de sortie, ainsi que les
  utilisateurs ou systèmes visés ;
* les mécanismes de qualité et d'exploitation : tests, validation continue,
  construction, livraison, installation, mise à jour, journaux et diagnostics ;
* les frontières de sécurité observables : données exclues ou sensibles,
  rôles et utilisateurs, accès réseau, données persistées et relations de
  confiance entre composants.

Tu peux parcourir systématiquement l'arborescence et consulter les sources
autorisées nécessaires à cette compréhension, sans te limiter aux seuls
documents initialement cités. Cette exploration globale ne permet ni la
lecture des sources exclues, ni une modification du projet.

Construis au fil de l'exploration une cartographie synthétique des répertoires,
des composants, des points d'entrée, des interfaces et des principaux flux
d'exécution. Pour chaque domaine identifié, conserve son niveau de couverture
pour la restitution : complète, partielle ou non explorée, avec une raison
factuelle lorsque la couverture n'est pas complète.

## 4. Neutralité de l’analyse

Pendant cette exploration :

* distingue clairement les faits observés des déductions ;
* ne présente pas une hypothèse comme un fait ;
* ne suppose pas qu’un élément absent est nécessairement manquant ;
* ne considère pas automatiquement une différence de conception comme une
  incohérence ;
* ne modifie aucun fichier ;
* ne propose pas spontanément de refactoring ou de changement d’architecture ;
* ne lance pas d’implémentation ;
* ne crée pas de spécification ou de changement OpenSpec.

L’objectif est d’abord de comprendre le projet tel qu’il existe.

Lorsqu'une divergence est observée entre le code, la documentation, les
spécifications ou la configuration, décris séparément les sources concernées,
le fait constaté et son impact apparent. Ne qualifie pas cette divergence de
défaut sans preuve. Les propositions de cadrage de la section 5 restent
distinctes des autres corrections ou évolutions, qui nécessitent une demande
explicite ; aucune proposition n’autorise une modification.

## 5. Propositions de cadrage soumises à validation

### État des documents et sources disponibles

Identifier les fichiers qui portent réellement les rôles de cadrage selon
`AGENTS.md` et les conventions du projet. Les noms de référence du cadrage
sont `PROJECT.md`, `TECHNICAL.md` et `BUILD.md`. Si un autre nom existe,
signaler sa fonction avant de proposer un nouveau fichier ; ne pas créer
de doublon ou recommander un renommage automatique.

Qualifier chaque document : à cadrer (inexistant ou quasi vide), partiel mais
déjà renseigné, suffisamment renseigné, ou en contradiction avec d’autres
sources. Cette qualification sert à décider si une proposition est justifiée :
un document est incomplet lorsque des informations importantes et étayées
nécessaires à son rôle manquent. Une information inexacte ou contradictoire
relève d’une divergence à signaler séparément pour `CGP`, même si elle figure
dans un document par ailleurs incomplet. Ne pas qualifier un document
d’incomplet sur la seule base d’une préférence de structure, d’informations
inconnues ou de détails qui ne sont pas nécessaires à son rôle. Quelques
titres ou formulations génériques sans information exploitable ne suffisent
pas à considérer le document comme renseigné.

La création ou l’amendement proposé est conditionné à cette évaluation :
présenter des propositions uniquement pour les documents absents ou dont
l’incomplétude est établie, et limiter chaque proposition au besoin démontré.
Si aucun document ne répond à ces critères, ne produire ni brouillon, ni lot
de proposition ; indiquer que les cadrages examinés sont suffisamment
renseignés au vu des sources explorées. La cartographie `DEVELOPMENT_MAP.md`
reste soumise à son processus dédié : signaler son état et recommander `ACL`
si nécessaire, sans proposer sa création ou son amendement dans un lot EDP.

Un document inexistant et un document quasi vide constituent le même besoin
pour EDP : proposer un cadrage initial complet à partir des éléments étayés
du projet.

Conserver les informations utiles éventuellement présentes dans un document
quasi vide. La différence matérielle entre création d’un fichier absent et
complément d’un fichier existant ne change pas la profondeur de l’analyse
ou de la proposition initiale. Justifier l’utilité du cadrage ; cette
catégorie n’est pas automatiquement un défaut. Les situations peuvent être
mixtes ; les traiter fichier par fichier.

Fonder les propositions sur le code, les interfaces, manifestes, scripts,
tests existants consultés sans exécution, documentation et spécifications
autorisés effectivement explorés. Pour chaque élément, distinguer :

* fait observé, avec sa source précise ;
* déduction, avec son raisonnement et son niveau de confiance ;
* intention ou choix proposé à confirmer ;
* information inconnue et question nécessaire pour la préciser.

Le code décrit un état actuel, pas nécessairement la finalité du produit,
l’architecture souhaitée ou une décision approuvée. Ne pas déduire une
priorité métier, une version minimale supportée ou une garantie de sécurité
de la seule présence d’une bibliothèque, d’un environnement ou d’un test.
Ne jamais annoncer qu’une construction ou un test a réussi sans preuve
d’exécution observée ; cette exploration n’en exécute aucun.

### Documents inexistants ou quasi vides : même cadrage initial

Proposer un contenu initial adapté au projet observé, sans remplir les
lacunes par un modèle générique présenté comme validé :

| Document ou rôle | Contenu à proposer lorsqu’il est étayé |
|---|---|
| `PROJECT.md` | But et périmètre observables, acteurs et usages identifiables, capacités, responsabilités des composants, frontières et exclusions ; séparer l’état actuel des objectifs à confirmer. |
| `TECHNICAL.md` | Technologies et conventions observées, interfaces et contrats, données, contraintes de compatibilité et principes techniques établis ; distinguer constat d’implémentation et choix normatif proposé. |
| `BUILD.md` | Mécanismes observés de construction, packaging, distribution et déploiement lorsqu’ils relèvent de ce cadrage, prérequis et validations documentés ; ne pas inventer de procédure opérationnelle ou de résultat de test. |

Rédiger dans la restitution les sections proposées avec un texte concret,
les sources correspondantes et les arbitrages restant ouverts. Si le projet
ne permet pas d’établir son but, sa cible ou ses contraintes, formuler les
questions indispensables et limiter le brouillon aux faits étayés. Un fichier
quasi vide ne doit pas recevoir seulement quelques retouches : proposer le
même cadrage initial que s’il était inexistant, en conservant son contenu
utile. Ne pas proposer la création des trois documents sans justifier
chacun de leurs rôles.

### Documents déjà renseignés à compléter

Conserver leur organisation et les décisions encore exactes. Proposer des
ajouts minimaux lorsque des informations importantes et étayées manquent
pour expliquer le projet. Indiquer la section existante, le constat qui
motive l’ajout et le texte proposé. Ne pas remplacer globalement un document
pour lui imposer une nouvelle structure.

Respecter la priorité des sources définie par `AGENTS.md`. Une divergence
entre sources établies, notamment avec une spécification validée ou une
décision explicite, appelle une analyse de cohérence et parfois un arbitrage.
Décrire les sources, le fait et son impact apparent, puis orienter vers `CGP`
sans proposer de texte correctif dans EDP. Une lacune documentaire indépendante
de cette divergence peut recevoir son propre lot EDP si elle est étayée.

Éviter les duplications entre documents : donner à chaque information son
emplacement de référence et proposer des renvois lorsque cela suffit.
Ne pas modifier les cadrages d’environnement, OpenSpec ou le code pour faire disparaître
une contradiction rencontrée pendant l’exploration.

### Lots de propositions et barrière de validation

Présenter chaque proposition comme un lot identifiable contenant :

1. le fichier ou rôle concerné et l’action envisagée : création, complément,
   rectification ou arbitrage ;
2. les faits et sources, avec chemins, symboles ou sections utiles et le
   périmètre de recherche lorsqu’une absence est annoncée ;
3. le passage existant concerné, s’il existe, et le texte concret proposé ;
4. l’utilité, le niveau de confiance, les inconnues et les décisions à confirmer ;
5. les impacts sur les autres cadrages, spécifications et travaux futurs,
   sans inclure leur modification dans ce lot par défaut ;
6. la priorité justifiée, les dépendances et les contrôles documentaires à
   prévoir après une éventuelle écriture ;
7. la décision attendue : valider le lot précis, l’ajuster, le différer ou le refuser.

Prioriser les informations indispensables à la compréhension du projet,
puis les compléments utiles. Signaler séparément les contradictions qui
empêchent de poursuivre et le besoin éventuel de `CGP`.
Ne pas inventer de priorité métier ou transformer une préférence de rédaction
en anomalie. Si aucun amendement utile n’est étayé, le dire sans créer de lot
artificiel.

Les propositions et brouillons sont restitués dans la conversation, sans
créer de fichier, même sous `output/` ou `reports/`. L’exploration se clôt
avec les lots en attente de décision ; elle n’exige pas leur acceptation
pour être achevée et ne traite jamais un silence comme une validation.

Toute création ou modification ultérieure nécessite une validation explicite
des lots, fichiers et contenus concernés, puis un mandat documentaire
distinct. EDP ne passe pas automatiquement de l’exploration à l’édition,
même lorsqu’un lot reçoit un avis favorable. Une validation documentaire
n’autorise ni implémentation, ni création ou modification OpenSpec, ni
archivage ou changement Git.

À la restitution, consulter `project_state_observe` et donner un avis sur le
jalon réellement constaté, même si `PROJECT_STATE` existe. Après application
et validation des modifications, le mandat documentaire réévalue le jalon
sur preuves selon le protocole CAB. La transition se traite alors sous
l’autorisation d’écriture applicable.

Le cadrage révisé ne rétrograde pas le jalon acquis. Au contrôle du mandat
documentaire, examiner une progression possible et motiver les preuves de
maturité à la révision observée. La valeur de `project.env` fait foi.

Si une suite est nécessaire pour une divergence entre sources établies,
recommander `CGP`. Si l’intention reste à formaliser, orienter vers `IDP` en
direct. Après validation d’un cadrage mature, proposer `SIP` ou `SIPP` si
aucune spécification n’est engagée, ou `CSP` ou `CSPP` si un référentiel
existant reste à compléter. Un doute sur des exigences existantes
peut relever d’ACSM/ACSMP. Ces suites restent conditionnelles et ne sont
jamais lancées automatiquement.

## 6. Sollicitation

Sollicite-moi uniquement lorsqu’une intervention est réellement nécessaire,
notamment en cas :

* de blocage empêchant de poursuivre utilement l’exploration ;
* d’ambiguïté importante impossible à résoudre à partir du projet ;
* de contradiction ou problème de cohérence significatif ;
* de décision nécessitant une interprétation qui pourrait modifier
  substantiellement l’analyse ;
* d’action exceptionnelle nécessitant mon approbation ;
* de demande située hors de ton champ d’action habituel.

Les interrogations mineures ou les incertitudes qui n’empêchent pas l’analyse
peuvent simplement être signalées dans la synthèse.

## 7. Restitution

À l’issue de l’exploration, produis une synthèse structurée permettant de
comprendre rapidement le projet.

Présente au minimum :

1. **But du projet**
2. **Périmètre identifié**
3. **Capacités principales**
4. **Organisation générale**
5. **Architecture ou composants structurants observés**
6. **Technologies et dépendances structurantes**
7. **Construction, exécution et déploiement**, lorsque ces éléments existent
8. **Organisation des spécifications**, lorsque le projet en possède
9. **État apparent du projet**
10. **Points nécessitant éventuellement une clarification**
11. **Instantané observé**, avec la révision Git et l'état de l'arbre de
    travail lorsqu'ils sont disponibles
12. **Cartographie des composants et flux principaux**
13. **Couverture de l’exploration**, avec son niveau par domaine et les limites
    rencontrées
14. **Cohérences ou divergences observées**, en séparant strictement les faits
    des interprétations
15. **Interfaces et contrats publics observés**
16. **Qualité et exploitation observées**
17. **Frontières de sécurité observées**
18. **État des cadrages**, document par document, et sources disponibles
19. **Brouillons et amendements de cadrage proposés**, uniquement si un ou
    plusieurs fichiers applicables sont absents ou incomplets, sauf demande
    d’observation seule ; sinon, indiquer qu’aucun n’est nécessaire
20. **Lots priorisés et décisions attendues**, avec textes, preuves, impacts
    et validations nécessaires avant toute édition, uniquement si un ou
    plusieurs cadrages sont absents ou incomplets ; sinon, motiver brièvement
    pourquoi aucune proposition de création ou d’amendement n’est nécessaire

Pour chaque élément important, privilégie ce qui est explicitement établi par
le projet. Pour chaque constat important, indique au moins un chemin de
fichier, un répertoire ou une commande de diagnostic en lecture seule qui en
constitue la source. Lorsque tu formules une déduction, indique clairement
qu’il s’agit d’une interprétation issue de l’exploration.

Limite les recommandations spontanées aux propositions de cadrage de la
section 5. Toute autre évolution nécessite une demande explicite. Si
l’observation seule a été demandée, ne présenter aucun brouillon ou lot
d’amendement ; signaler seulement les faits et limites de compréhension.

Restitue le rapport avec la couverture réellement atteinte. Ne présente
jamais une exploration partielle comme exhaustive.

# FIN DE JOB — BARRIÈRE DE TERMINAISON

Cette section constitue la barrière de terminaison de la session.

Avant de terminer :

1. Vérifie que la restitution distingue les faits, les déductions et les
   éventuelles incertitudes.
2. Indique les spécifications et changements OpenSpec consultés, ainsi que
   leur état observé, sans les modifier.
3. Confirme qu’aucun fichier, changement OpenSpec, archive, test produisant
   des artefacts, opération système ou accès réseau n’a été exécuté.
4. Indique les commandes de diagnostic en lecture seule utilisées, lorsqu'il y
   en a eu.
5. Signale les blocages, incohérences ou clarifications nécessaires.
6. Vérifie que les propositions de cadrage sont sourcées, que leurs textes
   et décisions attendues sont explicites et qu’aucune création, modification
   ou validation du développeur n’est présentée comme déjà réalisée.

La session est terminée après la restitution. N’archive, ne crée et ne modifie
aucun élément OpenSpec dans le cadre de ce prompt.

