# orchestrated-archived-change-revalidation-model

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

## Contrat métier commun du couple RCAM/RCAMP

Résoudre `RCAM` dans le catalogue Actions de CAB,
puis le lire intégralement avant le premier mandat métier. RCAM est la source
du contrat métier commun, y compris ses conditions d’entrée, autorisations,
paramètres métier, livrables, validations, maintenance documentaire
applicable et critères de réussite. Ses références méthodologiques conservent
leur portée et ne lancent aucun autre workflow.

RCAMP adapte uniquement les acteurs, mandats, réservations, preuves techniques,
état de reprise, paramètres techniques de session et clôture technique selon
`PROTOCOLE_PILOTAGE`. Ces adaptations ne créent aucune autorisation métier.
Les rappels ci-dessous ne constituent pas un contrat métier distinct. Une
divergence avec RCAM est signalée avant l’action concernée ; elle n’est pas
interprétée comme une dérogation. Les validations réservées au développeur
restent identiques. Les instructions explicites du développeur et les limites
techniques réelles restent applicables.

## Contrat de pilotage du projet

Les statistiques de cette session relèvent de la section « Statistiques des
sessions pilotées » de `PROTOCOLE_PILOTAGE`. En pilotage, appliquer ces
modalités communes ; les modalités statistiques du prompt direct restent
propres au mode direct.
Les objectifs, autorisations métier et conditions de réussite restent ceux
du présent prompt et de son contrat métier commun lorsqu'il existe.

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

## Production des rapports statistiques par le moteur CAB

CAB possède la génération et l’amendement des statistiques. Le codeur applique
le protocole installé, ouvre et ferme ses périodes en autonomie, puis consulte
les reçus de clôture. Le LLM ne calcule ni ne rédige STATISTICS.md et ne construit
pas un bilan statistique à la place du service.

Les STATISTICS.md locaux des changes sont l’unique source de vérité, actifs ou
archivés, amendés ou réalisés sur plusieurs RUN et sessions. PostgreSQL est leur
projection, synchronisée sur édition locale et au moins quotidiennement.
Le global du projet est généré automatiquement par CAB à partir de ces sources,
y compris en son absence initiale. Les verrous, reprises et effets incertains
appartiennent au service PostgreSQL ; aucun verrou fichier ni moteur autonome.
Un change ouvert sans session de codage n’exige pas de rapport. Les données
manquantes restent inconnues. Les rapports manuels et leur historique sont préservés.
L’orchestrateur n’intervient que pour exception ou revue finale, pas pour les
bascules, générations ou synchronisations couvertes par le mandat.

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

## Lecture intégrale, références et priorité

Lorsqu’un sigle de prompt est demandé, lire intégralement `PROMPTS/INDEX.md`,
résoudre le fichier associé, puis lire ce fichier intégralement avant toute
analyse, délégation ou action. Une citation, une analyse ou une modification
de ce prompt ne lance aucun RUN.

Lire intégralement RCAM et appliquer ses sections 1 à 8 comme contrat
métier de revalidation. Sa règle d'exécution directe est remplacée ici par
le pilotage défini dans `PROTOCOLE_PILOTAGE`. Aucune procédure technique
n'est héritée d'un autre prompt. Ces lectures ne lancent aucun sous-job.

Le présent prompt et le contrat commun `RCAM` remplacent toutes les clauses
de CISMP qui sélectionnent un nouveau change, implémentent, corrigent,
cochent des tâches, synchronisent des spécifications, archivent ou poursuivent
un cycle global. Aucun sous-job `SPCMP`, `ISMP` ou `RSMP` n’est lancé.
Une incohérence constatée est rapportée et ne déclenche aucune correction.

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

<SESSION NAME> = RCAMP<N> - revalidation de <CHANGE ARCHIVÉ>
<CHANGE ARCHIVÉ> = à demander au développeur si absent de l’invocation
<RUN ID> = identité native propre à cette revalidation
<DOSSIER SORTIE> = output/rcamp/<run_id>/
<AGENT ORCHESTRATEUR> = agent qui reçoit la demande du développeur
<AGENT CODAGE> = résolu selon PROTOCOLE_PILOTAGE
<ENVIRONNEMENT AGENT CODAGE> = à vérifier dans l’environnement réel
<VERSION> = 0.4

---

# JOB — Revalidation pilotée d’un change archivé : <SESSION NAME>

## 1. Cible et feu vert conditionnel

Appliquer d'abord la section 1 de RCAM. Si aucune cible explicite n'est
fournie, demander le nom complet du change archivé à revalider et attendre
sa résolution sans ambiguïté avant tout pilotage, test ou écriture de livrable.

L'invocation explicite de RCAMP et l'identification de la cible valent feu
vert conditionnel pour ce seul audit après réussite des préconditions de
`PROTOCOLE_PILOTAGE`. Ne pas redemander un accord prouvé, applicable et
non révoqué. Le nom du change n'autorise aucune correction, nouvel archivage
ou extension du périmètre.

## 2. Identité et contrat de revalidation

Vérifier la racine réelle, la session et la cible selon
`PROTOCOLE_PILOTAGE`, en appliquant le noyau du protocole et le mandat CAB.
Ouvrir un RUN piloté de revalidation avec `RCAMP` dans le cadrage.
Utiliser les étapes 1 Initialisation, 7 Vérifications, 8 Revue,
10 Nettoyage et 12 Clôture. Transmettre intégralement ACSP, RCAMP et le contrat
métier de RCAM avant le premier mandat. Les restrictions d'audit priment
sur toute instruction générique d'implémentation.

Protéger la cible archivée et son intention de revalidation selon le protocole,
sans créer de change actif ni déplacer l'archive pour satisfaire un outil.
Déclarer les sources en lecture, le seul fichier statistique retenu et les
livrables en écriture, ainsi que les ressources de test nécessaires. Déclarer
aussi séparément `DEVELOPMENT_MAP.md` et `openspec/BATCH_CODES.md` lorsqu’un
amendement conditionnel est nécessaire selon la section dédiée ; chaque fichier
relève d’un mandat distinct validé par l’orchestrateur, sans écriture pendant
l’inventaire en lecture seule. Le contrôle final distingue ces amendements
justifiés des différences inattendues, selon RCAM. Après vérification des
statistiques du change, consulter le reçu de génération CAB du global dérivé, sans transaction statistique ni rédaction par le LLM.
En cas de conflit, conserver cette même cible. Une incompatibilité prouvée
est rapportée sans modification d'infrastructure destinée à la contourner.

Les critères du contrat portent sur les tâches examinées, les tests, les
preuves, les livrables et la préservation de l'archive hors statistiques.
Aucun critère ne réclame un nouvel archivage, des tâches historiques cochées
ou l'absence globale de travail restant. Les prévols et la récupération
suivent exclusivement le protocole du projet.

## 3. Mandats d’audit et tests

Appliquer les sections 2 à 5 de `RCAM` à la seule archive réservée.
L’orchestrateur mandate l’inventaire, l’état initial, l’examen de chaque tâche
et les tests applicables. Il contrôle les preuves et les verdicts ; le dispositif de transport
ne prend aucune décision métier à sa place.

Avant chaque opération soumise à permission, présenter un mandat exact et
les effets déclarés selon `PROTOCOLE_PILOTAGE`. Conserver sa décision
et ses preuves corrélées ; une permission ne couvre aucune autre opération.
Employer les exécutables déclarés dans les cadrages d’environnement applicables.

Les mandats d’inventaire restent en lecture seule selon le verrou technique
du protocole. Les tests peuvent produire seulement les effets autorisés par
RCAM et déclarés dans leur manifeste. Transmettre à l’agent les autorisations
PostgreSQL et navigateur sans valeur secrète. Ne pas confondre analyse en
lecture seule et test produisant des artefacts ou utilisant une base de test.
Toutes les écritures de test restent dans l’atelier CAB sous /tmp à l’étape 7.

Un écart fonctionnel ou un test en échec devient une preuve d’audit. Continuer
les tâches indépendantes sans correction, sans déclencher `RSMP` et sans
relancer indéfiniment un échec reproductible. Une permission refusée ou non
corrélée suspend l’opération concernée ; elle ne permet aucun contournement.
Documenter les contrôles impossibles comme `NON VÉRIFIABLE` lorsque l’audit
peut néanmoins être achevé dans son périmètre.

## 4. Bilan et statistiques sous mandat distinct

Appliquer la section 7 de `RCAM` pour le bilan, avec
`<DOSSIER SORTIE> = output/rcamp/<run_id>/`. Produire le bilan tâche par tâche
dans `REVALIDATION.md`, sans écrire dans `tasks.md`.

Pour les statistiques de la revalidation ciblée, appliquer « Statistiques des
sessions pilotées » de `PROTOCOLE_PILOTAGE` : ce protocole porte seul la
procédure d'amendement ou de création, la collecte, les mandats et les contrôles.
La revalidation conserve les autorisations et limites métier de `RCAM`.

Conserver un état stable du code et de l’archive pendant les vérifications.
Si des écritures sont prévues, appliquer les protections et procédures de
publication de `PROTOCOLE_PILOTAGE` pour les seuls livrables autorisés.
Aucune synchronisation ou opération d'archivage n'est ainsi autorisée.
Vérifier les empreintes et revalider seulement les preuves affectées par un
changement de référence. Ne pas inventer de publication réussie ; si le
contrat technique exige un archivage pour cette livraison, signaler son
incompatibilité et demander la décision nécessaire sans contourner le gate.

### Mise à jour conditionnelle des statistiques globales

CAB possède la génération et l’amendement des statistiques. Le codeur applique
le protocole installé, ouvre et ferme ses périodes en autonomie, puis consulte
les reçus de clôture. Le LLM ne calcule ni ne rédige STATISTICS.md et ne construit
pas un bilan statistique à la place du service.

Les STATISTICS.md locaux des changes sont l’unique source de vérité, actifs ou
archivés, amendés ou réalisés sur plusieurs RUN et sessions. PostgreSQL est leur
projection, synchronisée sur édition locale et au moins quotidiennement.
Le global du projet est généré automatiquement par CAB à partir de ces sources,
y compris en son absence initiale. Les verrous, reprises et effets incertains
appartiennent au service PostgreSQL ; aucun verrou fichier ni moteur autonome.
Un change ouvert sans session de codage n’exige pas de rapport. Les données
manquantes restent inconnues. Les rapports manuels et leur historique sont préservés.
L’orchestrateur n’intervient que pour exception ou revue finale, pas pour les
bascules, générations ou synchronisations couvertes par le mandat.

## 5. Persistance et récupération

Le seul checkpoint est `output/rcamp/<run_id>/state.json`. Il comprend au
minimum `run_id`, `prompt`, `project_root`, `session_id`, `job_id`,
`change_id`, le chemin d’archive résolu, la version de réservation, `etat`,
`dernier_jalon_prouve`, `mandat_courant`, `terminal_gate`,
`prochaine_action`, `updated_at` et les références de preuves et d’amendements.
Les identifiants inconnus valent `null` ; aucun secret n’y est enregistré.
Seul l’orchestrateur met à jour ce checkpoint.

À chaque reprise, réconcilier la cible, les accords applicables, OpenSpec,
le pilotage, ses événements natifs, les empreintes et les livrables avant de reprendre le
premier jalon non prouvé. Ne pas créer un autre RUN pour la même reprise,
écraser un autre checkpoint, rejouer une permission consommée ou dupliquer
un amendement statistique déjà observé. Conserver les preuves encore valides.

En cas d'attente ou d'incident, appliquer la récupération prévue par
`PROTOCOLE_PILOTAGE`, après réconciliation des effets et permissions.
Préserver la cible, les preuves et les ressources des autres sessions.

Ne pas conclure au blocage terminal pour une simple attente opérationnelle.
Un risque, une écriture hors périmètre, une incompatibilité technique établie
ou une récupération sûre échouée impose en revanche un bilan `BLOQUÉ` avec
la décision indispensable. Une erreur dans les statistiques fait reprendre
seulement ce livrable ; elle ne relance ni archivage ni audit déjà prouvé.

Pendant une attente, traiter des événements de pilotage et les rapports, maintenir les cadences du
protocole et appliquer les pauses interruptibles du protocole.
Une attente de validation humaine n’autorise aucune opération dépendante.
Le checkpoint ne crée aucune automatisation de réveil ou de supervision.

## 6. Clôture propre au RUN de revalidation

Appliquer les critères de la section 8 de `RCAM`. `TERMINÉ` signifie que
l’audit du seul change demandé et ses livrables sont complets, même avec
des écarts ou limites documentés. Ne pas exiger l’absence d’autres changes
actifs ou la réussite de toutes les tâches pour clore cet audit. Ne pas
présenter sa clôture comme une conformité intégrale du change.

Avant toute restitution finale, vérifier les résultats réels, le rapport,
les statistiques amendées ou créées, la préservation de l’archive hors
statistiques et l’absence de correction du code, des tests et des spécifications.
Vérifier aussi les seuls amendements conditionnels de la cartographie et du
registre, ou motiver leur absence selon la section dédiée. Restituer aussi l’état de la maintenance du `STATISTICS.md` global selon
le contrat statistique CAB, y compris toute absence ou impossibilité, sans bloquer la clôture
pour ce seul motif. Traiter le dernier
rapport de l’agent de codage,
clôturer les mandats et résoudre les permissions natives du seul RUN.

Avant l’étape 12, obtenir et valider le reçu de l’étape 10 Nettoyage pour ce
RUN. Il doit attester la restitution de toutes les ressources de test,
y compris celles des essais échoués. Préserver les services et ressources
partagés lors de la clôture.
Aucune affirmation de l'agent ou ancienne preuve ne remplace les contrôles
actuels. Ne déclarer la réussite que lorsque ces contrôles et les livrables
requis sont prouvés dans le tour courant.
Si la clôture reste impossible, conserver un état de reprise factuel sans
annoncer une réussite ou un pilotage actif après son interruption.

Restituer les totaux par verdict, les écarts, les tests, les limites et les
liens des livrables. Ne pas sélectionner
un autre change ni appliquer les corrections proposées. Leur périmètre
nécessite une validation explicite et distincte du développeur.

---
Version : <VERSION>
