# specifications-and-changes-generation-model

Version : 0.0.5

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

## Contrat métier commun du couple GSCM/GSCMP

GSCM porte le contrat métier commun du couple : objectifs, périmètre,
conditions d’entrée, autorisations, paramètres métier, livrables, validations,
maintenance documentaire applicable et critères de réussite. GSCMP reprend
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

## Development Map et registre des codes de lot

Dans la racine réelle du projet cible, lire d’abord `DEVELOPMENT_MAP.md`
après les cadrages d’environnement applicables et avant les sources OpenSpec, selon l’ordre ci-dessus.
Examiner ensuite `openspec/BATCH_CODES.md` lors de l’analyse OpenSpec,
lorsqu’il existe et est non vide. Résoudre
le prompt ACL depuis le catalogue Actions de CAB ;
sa seconde partie définit les conventions de cartographie et de progression.
Cette consultation ne lance pas ACL.

### Codes de lot — conformité obligatoire à ACL

Avant toute création ou tout amendement autorisé d’un change, y compris de
ses tâches ou rapports, lire la première partie d’`ACL.md`, résolue depuis
le catalogue Actions de CAB, et respecter
l’ensemble de ses règles relatives aux codes de lot. Inclure ces exigences
dans le plan d’écriture et, en pilotage, dans les mandats concernés :

- conserver à l’identique les codes attestés, les identifiants techniques et
  les dossiers ; aucune renumérotation, réattribution ou correction de
  collision automatique ;
- fonder toute proposition de code sur l’objectif, les capacités et le
  périmètre documentés du change ; prolonger les familles, préfixes,
  séparateurs et largeurs existants, sans série générique `LOTxxx`,
  `LOT0001` ni sigle arbitraire ; justifier toute nouvelle famille ;
- avant toute allocation proposée, vérifier l’unicité sur tous les changes
  actifs et archivés et les réservations explicites, selon ACL ; ne pas
  confondre le code d’une dépendance avec celui du change. Une convention,
  collision ou couverture incertaine reste à arbitrer, sans allocation sûre
  revendiquée.

Une autorisation de créer ou d’amender un change, même automatique, ne vaut
pas autorisation d’attribuer ou de consolider son code. Ces opérations
relèvent du rapport préalable et de la validation explicite prévus par ACL ;
sa consultation ne lance pas ce processus. Sans code attesté, conserver le
repère provisoire « code non attribué » et recommander ACL, sans bloquer le
seul travail déjà autorisé ni inventer un code.

Après attribution validée, respecter le titre `# <CODE> — <Titre du change>`
dans `proposal.md`, sans double préfixe ni altération inutile du libellé ;
toute consolidation d’un titre existant est soumise au plan ACL. Le registre
`openspec/BATCH_CODES.md` est alors actualisé après vérification des
attributions, en fin du volet autorisé, selon ACL. La maintenance
conditionnelle ci-dessous reste distincte et n’autorise aucune attribution
ni annotation supplémentaire d’une archive.

### Sous-lots — normalisation et maintien selon ACL

Avant toute préparation ou tout amendement autorisé d’un change, lire aussi
la troisième partie d’`ACL.md`, résolue dans le catalogue Actions de CAB. Appliquer sa convention aux sous-lots
créés, affectés ou nécessaires dans le périmètre autorisé :

- titre `<CODE>-SL<NN> — <Libellé descriptif>`, séquence stable par change
  à partir de `SL01`, au-delà du maximum utilisé ou réservé ; aucun
  identifiant renuméroté ou réutilisé, même après abandon ;
- rattachement explicite à une ou plusieurs tâches existantes, objectif,
  périmètre, dépendances, critères de validation, état et preuves datées ;
- maintien de la section de référence des sous-lots dans le `tasks.md`
  existant lorsque son édition est autorisée, sans registre concurrent ;
  conservation des anciens noms comme libellés ou alias traçables.

Préserver groupes, numéros et libellés des tâches, cases et preuves historiques.
Une unité partielle validée ne suffit pas à cocher une tâche incomplète.
Sans code de lot attesté, garder le repère technique provisoire prévu par
ACL et signaler la normalisation définitive en attente, sans inventer de code.
En préparation, les contrôles sont futurs et les réalisations non prouvées
ne sont pas déclarées validées. En pilotage, inclure les sous-lots dans les
mandats, réserver les identifiants et sérialiser leurs écritures selon le
protocole du projet.

Cette maintenance ciblée relève de l’autorisation propre au prompt ; elle
ne lance ni ACL ni convergence globale et ne lève aucune phase de lecture
seule ou interdiction d’amender les tâches d’une archive. Restituer les écarts
hors périmètre pour traitement par ACL. Vérifier identifiants, rattachements,
couverture du périmètre modifié et preuves avant l’unité suivante ou le bilan.

### Fichiers absents, vides ou partiellement renseignés

Vérifier chaque fichier séparément. Pour tout fichier absent ou vide
(y compris limité à des espaces), indiquer simplement au développeur dans
le suivi de la conversation : « Exécuter ultérieurement le prompt ACL.md
pour générer ou compléter DEVELOPMENT_MAP.md et openspec/BATCH_CODES.md. »
Préciser le fichier concerné, sans répéter inutilement cet avis à chaque tâche.
Ne pas créer, initialiser ou remplir le fichier absent ou vide, ni lancer ACL
automatiquement. Continuer le périmètre autorisé à partir des sources OpenSpec
et preuves accessibles ; cette absence seule ne bloque pas la session.
Classer aussi les fichiers non vides avant de les utiliser :

- **squelette sans données exploitables** : titres seuls, tableaux sans entrée
  réelle, diagrammes vides ou textes d’attente ; le signaler comme non initialisé,
  recommander ACL et ne pas le remplir dans cette session ;
- **document exploitable mais incomplet** : au moins une entrée identifiant un
  change réel, avec une source vérifiable ; conserver les entrées acquises et
  amender uniquement celles affectées par les événements autorisés ci-dessous ;
- **document illisible ou incohérent** : signaler la limite, écarter les données
  non fiables du choix et ne pas reconstruire ou écraser le document.

Le classement est indépendant pour les deux chemins. L’un peut être amendé
sans que l’autre soit utilisable ; limiter alors les contrôles croisés aux
données accessibles et restituer la couverture partielle. L’absence d’entrée
pour un change n’atteste ni son absence de dépendance ni sa réalisation.
La complétion globale, l’initialisation d’un squelette et la reconstruction
relèvent d’ACL après validation de son plan ; aucun de ces besoins ne lance ACL.
Une anomalie localisée laisse utilisables les autres entrées vérifiées, sans
autoriser sa réparation globale. Ne pas assimiler ces limites à une preuve de
disponibilité ni bloquer le travail pour le seul défaut de ces documents.

### Choix et progression

Lorsqu’un choix de change ou de capacité à préparer relève de ce prompt,
croiser la cartographie et le registre disponibles avec les artefacts OpenSpec
et les `BLOCKERS.md` des candidats. Revérifier les prérequis déterminants.
Respecter d’abord la cible imposée, les priorités explicites, le périmètre
validé, les réservations et les barrières propres au prompt. Puis pondérer
le choix dans cet ordre : réalisabilité immédiate ; faible nombre et faible
difficulté des dépendances non satisfaites ; effet de déblocage direct puis
transitif ; unité cohérente réalisable et validable ; effort et incertitude
documentés. Expliquer le classement sans inventer de score ou de dépendance.
Un candidat partiellement réalisable reste pertinent si des unités
indépendantes utiles sont identifiées. Une disponibilité inconnue n’est pas
une disponibilité acquise. Réduire les blocages évitables sans masquer les
blocages réels ni omettre un `BLOCKERS.md` requis.
La cartographie ne remplace pas les sources de vérité, les preuves ou les
validations ; elle n’autorise aucune sélection interdite par ce prompt.

### Amendements conditionnels dans le périmètre autorisé

Comparer les deux documents utilisables à l’état réel après chacun des
événements suivants, dans le seul périmètre autorisé :

- création effective et autorisée d’un change ;
- modification autorisée d’un change existant ou d’une spécification affectant
  le périmètre, les tâches prévues, la couverture documentaire ou les dépendances ;
- tâche validée sur preuves puis cochée ;
- archivage autorisé réussi ;
- constat ou résolution d’un blocage sur preuves, notamment lors de la création
  ou de la mise à jour autorisée de `BLOCKERS.md` ;
- mise en place autorisée et vérifiée d’un prérequis modifiant la réalisabilité ;
- nouvelle preuve de revalidation ou invalidation d’une preuve modifiant une
  information actuelle de validation, de disponibilité ou de réalisabilité.

Amender chaque fichier si et seulement si cet événement affecte son contenu.
Une tâche cochée ou un blocage ne justifie pas une réécriture du registre si
ses correspondances, états, chemins et preuves sont inchangés. Rectifier les
seules indications devenues inexactes et référencer les nouvelles preuves
datées. Distinguer état documentaire, validation actuelle, livraison et
activation ; une nouvelle preuve positive ne prouve que ses critères vérifiés.
Conserver les états et preuves historiques, sans modifier les cases d’une
archive ni présenter une revalidation comme une nouvelle livraison.
Un constat issu d’une phase de lecture seule reste dans la restitution :
il n’autorise aucune écriture ni bascule automatique vers une phase de correction.

Dans `DEVELOPMENT_MAP.md`, actualiser les seuls nœuds, relations justifiées,
avancements, réalisabilités et orientations affectés. Dans
`openspec/BATCH_CODES.md`, actualiser les seules correspondances, états,
chemins et preuves affectés, notamment les liens après archivage. Conserver
strictement les codes existants, l’historique utile et les contributions
concurrentes. Ne pas attribuer ou renuméroter de code par cette maintenance.
Pour un change concerné sans code attesté, conserver son identifiant technique
dans une entrée provisoire explicitement « code non attribué », séparée des
correspondances code/change vérifiées du registre. Dans le diagramme, utiliser
cet identifiant technique comme repère provisoire, avec le même libellé et
un style distinct ; il ne constitue pas un code de lot ni une réservation.
Citer la source du change, sans inventer de dépendance ou d’avancement.
Signaler le besoin d’ACL pour l’attribution ultérieure ; après attribution
validée par ACL, remplacer le repère provisoire par le code attesté et mettre
à jour ses liens sans doublonner le change. Ne pas prétendre la couverture
des codes complète tant que cette entrée reste non résolue.

Cette autorisation documentaire complète les listes d’écritures permises
par ce prompt pour ces deux seuls fichiers déjà présents et exploitables.
Elle est distincte de l’exécution d’ACL : les barrières de rapport et de
validation propres à ACL ne sont pas réappliquées à cette maintenance.
En direct, l’autorisation du prompt couvre ces seuls amendements nécessaires,
dans le périmètre déjà autorisé, sans nouvelle validation ACL.
Elle ne permet ni création de change, ni coche, ni archivage supplémentaires,
ni écriture pendant une phase de lecture seule. Pour une opération soumise
à validation préalable, inclure les amendements nécessaires dans son plan.
En pilotage, l’agent de codage propose puis écrit sous mandats unitaires
distincts par fichier, après validation explicite de l’orchestrateur sur
preuves ; l’orchestrateur ne rédige pas ces amendements à sa place.
Les deux chemins sont des ressources partagées : vérifier les réservations,
sérialiser les écritures concurrentes et relire leur état juste avant édition
sans écraser les apports des autres sessions.

Vérifier la cohérence entre cartographie, registre et artefacts réellement
présents, les liens, les diagrammes affectés, UTF-8/LF et l’absence de doublons.
Une absence de changement nécessaire entraîne aucune écriture, même de date.
Après chacun de ces événements, effectuer et vérifier les amendements
nécessaires avant l’unité métier suivante ou la restitution finale.
En pilotage, les mandats documentaires distincts nécessaires à ces amendements
peuvent se succéder avant cette unité métier. Pour une clôture de blocage,
traiter le delta avant de libérer les ressources nécessaires à son écriture.
Si une autorisation manque, qu’un gel demeure ou qu’une écriture sûre est
impossible, ne pas contourner cette limite : consigner les amendements restant
à faire et leur motif dans les seules sorties déjà autorisées, sans déclarer
la maintenance réussie ni rouvrir automatiquement une session clôturée.
Après archivage, vérifier aussi les amendements avant le commit local ou les
publications lorsqu’ils sont prévus. Cette vérification documentaire ne
transforme pas un blocage en clôture réussie.
En cas d’échec, conserver les preuves acquises et reprendre seulement cet
amendement, sans réarchiver ni recocher les tâches. Restituer les fichiers
amendés, ceux laissés inchangés avec motif, les avis ACL et les limites ;
ne pas annoncer une maintenance réussie sans preuve.

## Lecture intégrale et références

Lorsqu’un sigle de prompt est demandé, lire intégralement `PROMPTS/INDEX.md`,
résoudre le fichier associé, puis lire ce fichier intégralement avant toute
analyse ou action. Une citation, une analyse ou une modification de ce prompt
ne lance aucune session.

Ce modèle reprend les méthodes d’inventaire et de cohérence d’`ACSM` et de
`RSM`, la préparation de `SPCM` et la progression de `CISM`. Il remplace leurs
conditions de sélection et de terminaison par les deux phases ci-dessous,
avec diagnostic de couverture préalable à toute écriture OpenSpec.
Ne pas lancer leur workflow, ouvrir une conversation enfant ou démarrer
l’implémentation comme conséquence de leur lecture.

Lorsqu’il est invoqué directement, l’agent réalise lui-même ce travail.
Ne démarrer ni OpenCode, ni CAB, ni sondes de pilotage. `GSCMP` applique les
règles métier de ce document comme contrat commun, y compris l’ordre de
lecture, la maintenance conditionnelle de la cartographie et du registre,
les paramètres métier et les sections 1 à 9. GSCMP ajoute uniquement les
modalités de pilotage, de persistance et de clôture technique, sans modifier
les objectifs, autorisations métier, livrables, validations métier ou critères
de réussite de GSCM.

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

<SESSION NAME> = GSCM<N> - spécifications et préparation des changes
<RUN ID> = identité propre à cette session, conservée à la reprise
<DOSSIER SORTIE> = output/gscm/<run_id>/
<PÉRIMÈTRE> = totalité des besoins établis par les cadrages et décisions validés
<MODE> = couverture par défaut ; référentiel uniquement sur demande explicite
<VERSION> = 0.4

---

# JOB — Analyse de couverture et préparation des changes manquants sans code : <SESSION NAME>

## 1. Objectif, applicabilité et autorisations

Dans le parcours du projet, recommander `SIP` ou `SIPP` pour le référentiel
initial complet, `CSP` ou `CSPP` pour un complément exclusivement
spécificatif, et `DIC` ou `DICP` pour la première déclaration exhaustive
sur référentiel mature. Après cette déclaration, GSCM couvre les changes
manquants démontrés, y compris aux états ultérieurs. Le mode couverture s’y
applique par défaut. Le mode référentiel répond au besoin explicitement
demandé d’écrire aussi les spécifications canoniques.

À la restitution de GSCM ou GSCMP, réévaluer le jalon avec CAB si les changes
validés modifient la couverture réelle du périmètre initial. La préparation
d’une évolution ultérieure ne change pas à elle seule le jalon du projet.
L’enregistrement d’une transition suit le mandat du protocole CAB.

Réaliser successivement :

1. **Phase 1 — Analyse complète de couverture** : inventorier les besoins
   établis par les cadrages et décisions validés, puis les comparer aux
   spécifications, à l’ensemble des changes actifs et à leurs deltas, ainsi
   qu’aux archives encore applicables. Démontrer les écarts avant toute
   écriture OpenSpec ; une couverture complète peut ne nécessiter aucune écriture.
2. **Phase 2 — Préparation conditionnelle** : réutiliser les changes
   pertinents, compléter ceux qui peuvent l’être et créer uniquement les
   changes nécessaires aux écarts démontrés restant non couverts, sans
   implémentation, génération de code ou archivage.

Le mode `couverture` s’applique par défaut : les évolutions normatives sont
préparées dans les artefacts et deltas des changes selon les conventions
du projet, sans modifier directement `openspec/specs/`. Le mode `référentiel`
conserve la génération ou complétion directe de ce référentiel, notamment
pour un projet initialement dépourvu de spécifications, uniquement si cette
opération est explicitement demandée. Ne pas déduire ce mode de l’absence
de spécifications, ni du seul nom GSCM. Les deux modes imposent le même
diagnostic préalable et les mêmes conditions de création des changes.

L’invocation explicite autorise les créations et amendements OpenSpec
justifiés par ce diagnostic dans les limites du mode demandé, des cadrages
et des décisions validés. Présenter l’inventaire, les écarts démontrés et le
plan concret des fichiers avant les écritures. Si ce plan reste dans le
périmètre déjà autorisé et ne nécessite aucun arbitrage nouveau, poursuivre
sans redemander la même validation.

Une contradiction avec une spécification validée, un choix structurant
manquant ou une extension fonctionnelle exige une décision explicite distincte
avant l’écriture concernée. Une modification des cadrages exige également
cette décision, sauf pour les seuls amendements conditionnels de
`DEVELOPMENT_MAP.md` selon la section dédiée. Présenter le
problème, les sources, les options, les fichiers et les impacts. Continuer
les lots indépendants autorisés ; ne pas inventer une décision pour atteindre
artificiellement une couverture totale.

Des cadrages vides ou limités à des titres ne suffisent pas à spécifier un
projet. Demander les informations indispensables et signaler les domaines
non spécifiables. La présence de code existant ne dispense pas de l’analyse ;
elle autorise seulement sa consultation ciblée, sans modification ou test.

## 2. Règles communes et écritures permises

Toujours s’exprimer en français. Lire `AGENTS.md`, puis les cadrages dans
l’ordre prévu, dont `DEVELOPMENT_MAP.md` après les cadrages d’environnement applicables, avant la
configuration, les spécifications et les changes OpenSpec applicables,
puis les conventions et les sources concernées. Résoudre la racine réelle,
les outils et leurs versions depuis les cadrages d’environnement applicables. Exécuter les commandes une par une, avec un appel distinct,
sans `&&`, `;`, `||` ni regroupement ; examiner chaque résultat avant la suite.
Préférer l’exécution hors sandbox seulement lorsque la plateforme l’autorise.

Ne lire, exposer ou indexer aucune source exclue ou secrète. Ne pas inspecter
l’état Git sans demande explicite. Aucun commit, push, changement de branche,
effet externe ou changement d’infrastructure n’est autorisé.

Les écritures métier de cette session se limitent aux artefacts OpenSpec
du plan autorisé, hors `openspec/changes/archive/`. En mode `couverture`,
`openspec/specs/` reste en lecture seule ; ses écritures sont réservées au
mode `référentiel` explicitement demandé et aux seuls écarts démontrés.
S’y ajoutent les amendements conditionnels de `DEVELOPMENT_MAP.md` et
`openspec/BATCH_CODES.md` déjà présents et exploitables, selon la section dédiée.
L’invocation autorise également les seuls livrables non versionnés
`<DOSSIER SORTIE>/PLAN.md`, `COUVERTURE.md`, `BILAN.md` et `state.json`.
Les archives et leurs statistiques sont conservées intégralement. Ne
renommer, déplacer, supprimer ou régénérer aucun élément existant sans
validation distincte. Ne réécrire ni les cadrages ni les autres prompts, hors
amendements conditionnels de `DEVELOPMENT_MAP.md` selon la section dédiée.

Si OpenSpec est absent ou incomplet, inventorier le minimum nécessaire à
son initialisation. Après le diagnostic préalable, l’invocation couvre la
création des seuls fichiers OpenSpec indispensables au travail justifié,
notamment sa configuration si elle manque, dans les limites du mode demandé.
Ne pas initialiser ou régénérer OpenSpec lorsqu’aucune écriture n’est nécessaire.
Examiner les effets de l’outil natif avant de l’utiliser. Une modification
d’OpenCode, de ses commandes ou skills générés, de dépendances ou d’un autre
fichier protégé reste soumise à une autorisation distincte. Ne pas installer
un outil manquant ou changer de schéma par commodité.

Ne produire ni code applicatif, ni squelette, modèle, migration, fixture,
test exécutable, script, configuration d’exécution ou artefact de build.
Décrire les contrats et comportements en spécifications ne constitue pas
une autorisation de générer leur implémentation. Ne lancer ni tests
applicatifs, PostgreSQL ou navigateur, ni construction ou déploiement.

## 3. Phase 1 — Inventaire complet et diagnostic de couverture

Analyser intégralement les cadrages disponibles et cartographier toutes les
capacités fonctionnelles et techniques qu’ils établissent. Examiner l’ensemble
des spécifications et changes pertinents de manière progressive et ciblée,
sans parcourir inutilement tout le code ou les sources exclues. Cette analyse
est en lecture seule pour OpenSpec, les cadrages, la cartographie et le
registre ; seuls les rapports et l’état de session autorisés peuvent être
écrits. Ne créer ni compléter de spécification ou de change avant son résultat.

Avant toute écriture, conserver l’inventaire des chemins et les empreintes
des artefacts existants autorisés à la lecture qui seront concernés, ainsi
que des archives et fichiers hors périmètre à préserver. Ne lire ni hacher
de fichier exclu. Ces références servent au contrôle final et à la reprise.

Distinguer le projet limité aux cadrages, le référentiel partiel et le
référentiel déjà spécifié. Pour chaque domaine, relever les sources, objectifs,
responsabilités, acteurs, interfaces, données, contraintes, prérequis et
dépendances. Qualifier séparément : cadré, spécifié, change actif, couverture
historique archivée, implémentation documentée et état non vérifiable.
Une spécification présente ou un change archivé ne prouve pas à lui seul
une conformité actuelle de l’implémentation.

Construire dans `COUVERTURE.md` une matrice :
**source de cadrage → capacité → exigence cible → scénarios → critères →
spécifications existantes → changes actifs et deltas → archives applicables →
couverture cumulée → écart résiduel → action justifiée**.
Conserver les identifiants existants ; pour une exigence nouvelle, employer
les conventions du projet et une référence stable. Vérifier la couverture
dans les deux sens pour repérer omissions, doublons et exigences sans source.

Évaluer l’union des périmètres de tous les changes pertinents : plusieurs
changes peuvent couvrir ensemble une exigence. Pour chaque correspondance,
citer les chemins et exigences, scénarios ou critères probants ; une simple
mention du sujet dans une proposition ne prouve pas sa couverture. Examiner
la cohérence des deltas entre eux et avec les spécifications de référence,
sans considérer des intentions contradictoires comme une couverture cumulable.
Une absence dans `openspec/specs/` ne démontre pas à elle seule un manque si
des deltas actifs cohérents préparent déjà l’exigence cible.

Qualifier chaque besoin `COUVERT`, `PARTIELLEMENT COUVERT`, `NON COUVERT`
ou `NON VÉRIFIABLE`, avec les preuves et la part résiduelle. Distinguer la
couverture documentaire, la complétude des artefacts, la réalisabilité et
l’implémentation : un change bloqué par une dépendance de développement peut
déjà couvrir le besoin et ne justifie pas un doublon. Une spécification seule
ne démontre pas que son implémentation est réalisée ou planifiée.

Rechercher les contradictions, ambiguïtés, lacunes, exigences orphelines,
critères non vérifiables et hypothèses non validées. Distinguer complément
nécessaire au besoin établi, clarification, extension à arbitrer et sujet
à traiter dans un lot distinct. Un périmètre volontairement limité n’est
pas incomplet par défaut.

Si l’analyse révèle des archives couvrant la même capacité ou des
périmètres historiques qui se chevauchent, citer les éléments probants
et recommander `FCM` pour examiner un regroupement. Poursuivre le
bilan des écarts. Cette orientation ne déclenche ni factorisation ni
retrait d’archive.

Préparer `PLAN.md` : capacités à créer, exigences à conserver ou amender,
fichiers concernés, raisons et sources, dépendances, validations, décisions
manquantes et ordre des lots. Ne pas réduire cette analyse aux trois
prochains candidats ni s’arrêter au premier change actif.

Le diagnostic conclut explicitement à une couverture complète, à des écarts
démontrés ou à une couverture partiellement non vérifiable. Une incertitude
ne vaut ni lacune démontrée ni couverture acquise. Présenter ce résultat
avant toute écriture OpenSpec. Si aucun écart ne nécessite d’écriture,
passer aux contrôles et au bilan sans réécrire OpenSpec, la cartographie ou
le registre, même pour changer une date. Aucun rapport ou état de session
ne constitue une autorisation implicite de modification de ces sources.

## 4. Préparation de la cible et mode référentiel explicite

En mode `couverture`, décrire les exigences cibles nécessaires au plan puis
les préparer en phase 2 dans les artefacts et deltas des changes, selon le
schéma et les conventions du projet. Ne pas modifier les spécifications de
référence ni recopier les deltas déjà présents dans des changes cohérents.
Les règles de qualité ci-dessous s’appliquent également à ces deltas.

Uniquement en mode `référentiel` explicitement demandé, après démonstration
des écarts et présentation du plan, produire ou compléter les capacités
nécessaires dans `openspec/specs/<capacité>/spec.md` selon le schéma et les conventions
réellement retenus. Préserver les exigences validées et les identifiants
existants ; traiter leurs contradictions par l’arbitrage prévu en section 1.
Ne pas recopier tout le cadrage dans chaque capacité ou créer une capacité
par phrase lorsque des responsabilités cohérentes peuvent être regroupées.

Rédiger les exigences en français avec les mots-clés RFC 2119 autorisés par
le projet, en majuscules. Donner à chaque exigence des scénarios vérifiables,
des critères observables et ses frontières : entrées, résultats, refus,
erreurs et garanties lorsqu’ils sont applicables. Décrire les dépendances
et contrats entre capacités sans imposer de technologie ou de choix métier
absent des décisions validées.

Couvrir les dimensions pertinentes : cas nominaux et limites ; sécurité et
autorisations ; données, intégrité et concurrence ; compatibilité, migration
et retour arrière ; exploitation, observabilité, construction et distribution ;
interface, accessibilité et internationalisation si elles sont concernées.
Motiver les dimensions non applicables ; ne pas transformer cette grille
en fonctionnalités supplémentaires imposées à tous les projets.

Les spécifications ou deltas préparés décrivent la cible attendue. Leur rédaction
ou validation structurelle ne signifie pas que le comportement est déjà
implémenté, testé, livré ou fonctionnellement approuvé. Conserver ces états
distincts dans la matrice de couverture.

Après chaque lot, relire les artefacts touchés et leurs relations directes,
mettre à jour la matrice et exécuter les validations documentaires OpenSpec
applicables. Corriger uniquement les erreurs de rédaction ou de cohérence
dans le périmètre autorisé. Conserver les besoins encore soumis à décision
dans le plan, sans marqueur de code ni exigence normative inventée.

## 5. Transition entre les deux phases

Passer à la phase 2 uniquement pour les écarts démontrés lorsque l’analyse
du périmètre est complète, les sources sont tracées, la cible des lots est
définie et les validations applicables à ce stade sont réussies. En mode
`couverture`, la rédaction des deltas relève de la phase 2 ; ne pas exiger
leur présence dans le référentiel pour autoriser leur préparation. En mode
`référentiel`, vérifier d’abord les compléments directs autorisés. Si une
décision bloquante empêche de stabiliser la cible,
demander cet arbitrage avant d’ouvrir des changes fondés sur des hypothèses.
Une poursuite limitée à des domaines indépendants exige un périmètre partiel
explicite ; ne pas le présenter comme la couverture complète du projet.
En l’absence de travail à préparer, la phase 2 est `SANS OBJET`, avec une
justification dans le bilan ; aucun change artificiel n’est requis.

Conserver un point de référence des spécifications et des changes avant
la préparation des lots. L’existence d’un change actif n’empêche pas cette
phase : ce prompt prépare un ensemble de travaux futurs, et non un unique
prochain change comme SPCM.

## 6. Phase 2 — Ouvrir tous les travaux restant à préparer

Une spécification n’a pas elle-même un état « ouverte » : ce sont ses lots
de changement qui sont actifs ou archivés. Pour chaque exigence dans sa
version cible, établir sa couverture observée :

| Situation | Action |
|---|---|
| Déjà couverte par un change actif cohérent | Réutiliser ce change ; compléter seulement ses artefacts manquants dans le périmètre autorisé. |
| Partiellement couverte par un ou plusieurs changes actifs | Isoler la part manquante ; compléter un change si elle relève de son objectif et si son état le permet, sinon préparer un complément distinct justifié sans perturber les travaux en cours. |
| Couverture historique archivée toujours applicable, sans nouvel écart établi | Référencer l’archive et ne pas rouvrir le travail. |
| Exigence nouvelle, amendée ou travail restant sans change actif correspondant | Ouvrir un change ou un complément distinct couvrant précisément le travail non couvert. |
| État d’implémentation ou couverture incertain | Examiner les preuves autorisées ; signaler l’incertitude et demander l’arbitrage indispensable avant de créer un doublon. |
| Aucun travail d’implémentation nécessaire | Justifier cette situation dans la matrice ; ne pas créer un change vide pour remplir un quota. |

Pour chaque création, consigner l’exigence cible non couverte, la preuve du
manque après comparaison cumulée et la raison pour laquelle réutiliser ou
compléter les changes existants ne suffit pas. Le nouveau change couvre
uniquement la part résiduelle justifiée. Une dépendance de développement
manquante ou l’absence de test implémenté ne démontre pas ce manque.

L’archivage historique d’une ancienne version ne couvre pas automatiquement
une exigence nouvelle. Inversement, des cases anciennes non cochées ne
justifient pas une réouverture. Une revalidation du code, si elle est demandée,
relève d’une session distincte RCAM/RCAMP ; ne pas l’exécuter ici.

Découper les travaux en lots cohérents, vérifiables et compatibles avec les
dépendances réelles. Ne pas imposer une relation un pour un entre capacité,
exigence et change. Préparer tous les lots nécessaires, successivement,
sans attendre leur implémentation et sans sélectionner seulement le premier.
Un cycle de dépendances doit être signalé et résolu au niveau spécificatif
ou soumis à décision, sans inventer de prérequis livré.

Avant chaque création, revérifier les changes actifs, les archives et, en
mode piloté, les réservations. La clé d’intention associe capacité, exigence,
version cible et résultat attendu ; un autre nom ne rend pas deux changes
indépendants. Préserver un change existant en cours et ses cases historiques.
Ne pas fusionner, renommer ou réattribuer silencieusement son travail.

## 7. Artefacts de chaque change et compatibilité OpenSpec

Créer ou compléter les artefacts exigés par le schéma : proposition,
conception lorsqu’elle est requise, références ou deltas de spécifications,
et tâches. Inclure objectif, périmètre, exclusions, sources normatives,
dépendances, risques, impacts, critères d’acceptation et contrôles futurs.
Les nouveaux changements restent sous `openspec/changes/<change>/`.

Toutes les nouvelles tâches de développement et de validation future
restent `[ ]`. Ne générer aucun code ou test pour les compléter. Ne cocher
ni décocher les tâches historiques pour donner artificiellement un état
« prêt ». Une validation documentaire réussie ne vaut pas réussite des
tests prévus pour le développement futur.

Distinguer les changes qui feront évoluer les exigences de ceux qui
implémenteront seulement des exigences déjà présentes dans le référentiel.
Pour ces derniers, référencer précisément les exigences à réaliser et
utiliser le mécanisme natif prévu par le schéma et la version installés pour
un change sans modification normative. Vérifier ce contrat avant génération.
Ne pas ajouter de faux deltas `ADDED` pour des exigences déjà présentes, ni
fabriquer des `MODIFIED` identiques pour contourner une validation. Si aucun
mécanisme compatible n’est disponible, présenter l’adaptation nécessaire
avant de modifier un schéma ou une configuration ; ne pas prétendre le
change prêt à développer.

Ne pas synchroniser prématurément les deltas d’un change en attente pour
simuler sa livraison. Seul le mode `référentiel` explicitement demandé a
son autorisation propre de rédaction directe de la cible ; il ne constitue
ni l’application ni l’archivage des changes préparés en phase 2. En mode
`couverture`, les évolutions restent dans les deltas en attente. Ne lancer
aucune commande d’application, d’archivage ou de génération de code.

Un change peut être prêt à auditer tout en dépendant d’un autre lot pour
son développement. Indiquer séparément complétude documentaire, résultat
de validation structurelle, décisions manquantes et prérequis de développement
futur. Ne pas annoncer tous les changes immédiatement exécutables si leurs
dépendances ne sont pas encore réalisées.

## 8. Validations, état de reprise et limites de preuve

Vérifier UTF-8/LF, syntaxe et structure des artefacts, unicité des identifiants,
liens et références, cohérence entre capacités et changes, absence de
couverture en double, traçabilité des cadrages et tâches laissées non cochées.
Contrôler la preuve de chaque écart et de chaque choix de création ou de
complément, ainsi que l’absence d’écriture OpenSpec avant le diagnostic.
En mode `couverture`, vérifier que `openspec/specs/` est resté inchangé.
Exécuter les validations OpenSpec prévues par les outils du projet, avec
l’exécutable déclaré dans les cadrages d’environnement applicables. Ne pas désactiver la validation pour
faire passer un lot incohérent. Distinguer réussite, échec, contrôle non
exécuté, indisponible et non applicable, avec leur motif.

Vérifier que les archives et les fichiers hors périmètre sont restés
inchangés au moyen des inventaires et empreintes des seules sources autorisées
concernées, sans lire de secrets ou utiliser Git sans autorisation. Une
modification concurrente impose une réconciliation et invalide les seules
preuves affectées ; ne jamais écraser le travail d’un autre RUN.

Conserver dans `state.json` l’identité de la session, la phase, le périmètre,
les sources et décisions applicables, le mode retenu et sa source, le
diagnostic initial, le plan, la couverture, les fichiers
touchés, les validations et preuves, les lots préparés et la prochaine action.
À la reprise, relire l’état réel et reprendre au premier jalon non prouvé.
Ne pas dupliquer une capacité, un change ou une écriture déjà observée ;
ne pas supposer qu’une ancienne validation reste valable après modification.

## 9. Clôture et transmission pour audit futur

Les états sont `INVENTAIRE`, `SPÉCIFICATIONS`, `ATTENTE_DÉCISION`,
`PRÉPARATION_CHANGES`, `CONTRÔLE_FINAL`, `TERMINÉ` ou `BLOQUÉ`.

`TERMINÉ` exige le diagnostic achevé et la préparation des seuls écarts
démontrés, ou la phase 2 justifiée `SANS OBJET` : chaque besoin établi est
relié à des spécifications ou deltas cohérents et chaque travail nécessaire
est couvert par un change actif préparé, une archive toujours applicable ou une absence
de travail justifiée. Tous les contrôles requis ont leurs preuves, les
dépendances et limites sont explicites, et aucun code n’a été généré.
Une clôture réussie avec **zéro change créé** est explicitement possible,
notamment lorsque la couverture initiale est complète ou que les seuls
compléments nécessaires ont été intégrés à des changes existants. Sans
écriture nécessaire, seuls les rapports et l’état de session sont produits.
La présence de changes actifs n’est pas un motif d’inachèvement.
Ne pas appliquer la condition terminale de CISM exigeant
que tous les changes soient implémentés et archivés.

Si une décision ou une limite technique empêche cette couverture, restituer
un bilan partiel et les décisions indispensables sans déclarer le projet
entièrement spécifié. Une interruption donne un point de reprise factuel,
jamais une réussite automatique.

Produire `BILAN.md` : état initial, mode retenu et sa justification, cadrages
analysés, diagnostic initial, couverture finale et écarts résiduels,
spécifications ou deltas créés ou amendés, changes réutilisés, complétés et
créés avec leurs nombres séparés, archives référencées, dépendances,
validations réellement exécutées, fichiers touchés ou laissés inchangés
avec motif et décisions restantes. Distinguer couverture complète sans
création, écarts démontrés traités et couverture partiellement non vérifiable ;
ce dernier constat interdit une déclaration de couverture globale réussie.
Fournir les liens de `PLAN.md` et `COUVERTURE.md`.

Recommander ensuite ACSM, ou ACSMP en contexte piloté, pour auditer le
référentiel et les changes préparés. Ces prompts analysent et ne développent
pas le code. Le développement nécessitera plus tard un mandat explicite
adapté, par exemple ISM/ISMP ou SCM/SCMP. Ne lancer automatiquement aucun
audit, aucune session de codage ni aucun autre prompt.

Arrêter après ce bilan. Ne rien archiver et ne générer aucun
`STATISTICS.md` d’archivage : aucun archivage n’a eu lieu.

---
Version : <VERSION>
