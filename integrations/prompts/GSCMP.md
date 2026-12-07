# orchestrated-specifications-and-changes-generation-model

Version : 0.0.4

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

Résoudre `GSCM` dans le catalogue Actions de CAB,
puis le lire intégralement avant le premier mandat métier. GSCM est la source
du contrat métier commun, y compris ses conditions d’entrée, autorisations,
paramètres métier, livrables, validations, maintenance documentaire
applicable et critères de réussite. Ses références méthodologiques conservent
leur portée et ne lancent aucun autre workflow.

GSCMP adapte uniquement les acteurs, mandats, réservations, preuves techniques,
état de reprise, paramètres techniques de session et clôture technique selon
`PROTOCOLE_PILOTAGE`. Ces adaptations ne créent aucune autorisation métier.
Les rappels ci-dessous ne constituent pas un contrat métier distinct. Une
divergence avec GSCM est signalée avant l’action concernée ; elle n’est pas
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

Lire intégralement `PROMPTS/GSCM.md`. GSCM est la source du contrat métier
commun : ordre de lecture, maintenance conditionnelle de la cartographie et
du registre, paramètres métier et sections 1 à 9. GSCMP conserve les mêmes
objectifs, périmètre, autorisations métier, phases, modes, livrables, validations
métier et critères de réussite. Ses rappels de ces règles ne constituent pas
un contrat métier distinct ni une dérogation à GSCM.

Seules les modalités d’exécution changent : l’exécution directe est remplacée
par le pilotage selon `PROTOCOLE_PILOTAGE`, avec les acteurs, mandats,
réservations, preuves techniques, état de reprise et clôture technique requis.
Le nom de session, l’identité native du RUN et le dossier de sortie sont adaptés
à GSCMP. Ces adaptations n’étendent pas les écritures métier ; les décisions
réservées au développeur et les phases de lecture seule restent applicables.
En cas de divergence métier avec GSCM, la signaler avant l’action concernée ;
ne pas interpréter la variante comme une autorisation supplémentaire.

Ces lectures ne lancent aucun autre workflow. Les références méthodologiques
de GSCM conservent leur portée ; SPCMP n’ajoute ni condition de sélection ni
règle de terminaison à GSCMP. Ne pas exécuter les sous-jobs de codage ISMP
ou de reprise RSMP automatiquement.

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

<SESSION NAME> = GSCMP<N> - spécifications et préparation des changes
<RUN ID> = identité native du RUN, conservée entre ses lots
<DOSSIER SORTIE> = output/gscmp/<run_id>/
<PÉRIMÈTRE> = totalité des besoins établis par les cadrages et décisions validés
<MODE> = couverture par défaut ; référentiel uniquement sur demande explicite
<AGENT ORCHESTRATEUR> = agent qui reçoit la demande du développeur
<AGENT CODAGE> = résolu selon PROTOCOLE_PILOTAGE, limité ici au travail spécificatif
<ENVIRONNEMENT AGENT CODAGE> = à vérifier dans l’environnement réel
<VERSION> = 0.4

---

# JOB — Couverture et changes manquants préparés sous pilotage : <SESSION NAME>

## 1. Feu vert et périmètre

Appliquer les frontières par état de `GSCM`. `SIPP` couvre le référentiel
initial complet, `CSPP` le complément exclusivement spécificatif et
`DICP` la première déclaration exhaustive sur référentiel mature. GSCMP
couvre les changes manquants démontrés. Le mode référentiel reste explicite
si le canon doit lui aussi être complété.

L'invocation explicite de GSCMP autorise ce RUN spécificatif sous les
conditions de la section 1 de GSCM et vaut feu vert conditionnel après
réussite des préconditions de `PROTOCOLE_PILOTAGE`. Ne pas redemander
un accord prouvé, toujours applicable et non révoqué. Présenter le plan des
fichiers avant les écritures et demander uniquement les décisions indispensables
absentes. Une incohérence avec une décision validée ou une extension de périmètre
ne peut pas être approuvée par l'orchestrateur à la place du développeur.

## 2. Identité et contrat spécificatif

Vérifier l'identité réelle du projet et de la session selon le protocole.
Transmettre intégralement ACSP, GSCM, GSCMP et le périmètre à l'agent ; les
restrictions spécificatives priment sur les instructions de codage génériques.
Ne créer aucune conversation enfant pour exécuter un autre workflow.

Définir uniquement un contrat de préparation documentaire. Ses critères
excluent code métier, tests applicatifs, archivage et livraison fonctionnelle.
Les prévols techniques éventuels et la maintenance du pilotage sont définis
exclusivement par `PROTOCOLE_PILOTAGE` ; ils n'étendent pas ce périmètre.

## 3. Phase 1 — Diagnostic préalable et préparation de la cible sous contrôle

Appliquer les sections 2 à 5 de GSCM avec
`<DOSSIER SORTIE> = output/gscmp/<run_id>/`. L’orchestrateur mandate d’abord
l’analyse en lecture seule et contrôle la cartographie complète, les
contradictions et le plan de couverture. La présence de changes actifs ou
d’une spécification partielle ne met pas fin à cet inventaire.

Avant toute écriture OpenSpec, vérifier l’union des périmètres, exigences,
scénarios, critères et deltas des changes actifs, les spécifications et les
archives encore applicables. Contrôler les preuves du diagnostic et les
écarts résiduels ; un blocage de développement ne supprime pas une couverture
documentaire démontrée. Une simple mention de sujet ne suffit pas, et une
incertitude ne justifie pas un nouveau change. Le mandat de lecture seule
n’autorise que les rapports et l’état de session prévus en sortie.

Si l’analyse révèle des archives couvrant la même capacité ou des
périmètres historiques qui se chevauchent, citer les éléments probants
et recommander `FCMP` pour examiner un regroupement. Poursuivre le
bilan des écarts. Cette orientation ne déclenche ni factorisation ni
retrait d’archive.

Tracer le mode retenu dans le plan, les mandats et le checkpoint. En mode
`couverture`, exclure `openspec/specs/` des ressources en écriture et préparer
la cible dans les artefacts et deltas des changes en phase 2. En mode
`référentiel`, vérifier la demande explicite avant tout mandat d’écriture
directe ; l’orchestrateur ne peut activer ce mode de sa propre initiative.
Si aucun écart ne nécessite d’écriture, passer aux contrôles et à la clôture
sans modification OpenSpec, de la cartographie ou du registre.

Réserver les intentions et ressources des lots spécificatifs selon le
contrat natif avant les écritures. Déclarer les cadrages et sources concernés
en lecture et les seuls artefacts OpenSpec et livrables autorisés en écriture.
Lorsqu’un amendement conditionnel est nécessaire, déclarer aussi séparément
`DEVELOPMENT_MAP.md` et `openspec/BATCH_CODES.md` en écriture, sous mandats
distincts par fichier selon la section dédiée ; les autres cadrages restent
en lecture seule. Cette exception ne s’applique pas à la phase de diagnostic.
Les identifiants techniques de préparation ne prouvent pas l’existence
d’un change OpenSpec : ne pas présenter une réservation comme un dossier
créé. Si le contrat ne peut représenter ce travail préparatoire, rapporter
la limite et l’adaptation indispensable au lieu d’inventer un change fictif.

Avant chaque écriture OpenSpec, l’agent présente les fichiers précis, les
modifications, leurs sources et les contrôles attendus. L’orchestrateur
vérifie également le diagnostic préalable, la preuve du manque, le choix de
compléter ou de créer et le mode autorisé, puis donne sa validation explicite
corrélée sous mandat unitaire. Il peut approuver les travaux déjà autorisés
dans les cadrages validés, sans redemander chaque décision technique ;
il ne peut valider une nouvelle orientation fonctionnelle ou modifier
une décision réservée au développeur.

Appliquer les mandats et permissions définis par `PROTOCOLE_PILOTAGE`,
avec les seules cibles et ressources autorisées. Une réservation ne vaut
pas approbation. Employer les exécutables déclarés dans les cadrages d’environnement applicables.

Après chaque lot, relire les fichiers et les résultats de validation,
mettre à jour le plan et la couverture, puis poursuivre le lot indépendant
autorisé suivant. N’étendre ni les ressources ni le périmètre sans le
contrôle approprié ; une nouvelle décision structurante reste à demander.

## 4. Phase 2 — Préparation de tous les changes manquants

Appliquer les sections 6 et 7 de GSCM après le contrôle de transition.
Inventorier les changes actifs, archives et réservations, réutiliser les
changes pertinents, compléter ceux dont l’objectif et l’état le permettent
et ouvrir uniquement les lots résiduels démontrés. Justifier pour chaque
création l’exigence manquante, la preuve du manque et l’insuffisance d’un
réemploi ou complément des changes existants. Réserver atomiquement
le change et son intention avant création ou amendement selon le protocole,
puis vérifier la propriété et les ressources réellement attribuées.

Traiter un seul change réservé à la fois, sous le même RUN parent. Avant
la bascule, traiter le dernier rapport, clôturer les mandats et réconcilier
les effets du lot précédent. Transmettre les cadrages et preuves nécessaires
au lot suivant. Les identités de session, prévols et changements de contrat
suivent exclusivement `PROTOCOLE_PILOTAGE`.

En cas de conflit, ne pas modifier le change détenu par un autre RUN.
Préparer un lot indépendant compatible ou attendre la ressource. Un change
encore à préparer mais réservé ailleurs, une dépendance empêchant sa
préparation ou une couverture incertaine ne permet pas de déclarer toute
la phase terminée. Ne pas élargir l’intention pour contourner une réservation.

La préparation ne dépend pas de l’implémentation des lots antérieurs :
documenter ces dépendances futures sans les déclarer satisfaites. La
complétude du schéma, les références normatives et les critères de validation
doivent être réels. Ne pas fabriquer de deltas pour des exigences déjà
présentes ou désactiver une validation afin de rendre le change acceptable.

Après chaque lot préparé, le livrer comme préparation documentaire, puis
passer au suivant dans le RUN parent. Ne pas rendre de réponse finale ou
arrêter le pilotage entre ces lots pour le seul motif qu’un lot est préparé.
Le RUN se clôt après les deux phases prouvées, ou avec un bilan partiel pour
blocage ou interruption selon GSCM ; un premier change créé
ne constitue pas à lui seul une réussite globale. Si le
diagnostic n’identifie aucun travail à préparer, la phase 2 est `SANS OBJET` :
ne créer ni change, ni réservation, ni job de préparation artificiel.

## 5. Publication documentaire et limites des autorisations

Appliquer les protections, validations et procédures de publication définies
par `PROTOCOLE_PILOTAGE` pour les seules écritures documentaires autorisées.
Vérifier le référentiel combiné et les preuves affectées avant d'annoncer
une publication. Toute extension de ressources doit respecter ce protocole
et ne constitue pas une extension du périmètre métier.

Ici, une publication désigne exclusivement les artefacts spécificatifs
préparés dans la référence commune. Elle n’autorise aucun Git, archivage,
déploiement ou synchronisation des deltas d’implémentation. Les changes
restent ouverts et leurs nouvelles tâches de développement restent `[ ]`.
Si la version du gate technique exige un archivage pour livrer ce contrat,
signaler l’incompatibilité ; ne pas l’effectuer pour satisfaire le contrôleur.

Ne produire aucun rapport statistique d’archivage, puisque rien n’est
archivé. Une télémétrie technique déjà requise par le protocole conserve
son périmètre autorisé et ne justifie pas un nouveau livrable ou un accès
exclu. Les archives et les statistiques existantes restent inchangées.

## 6. Persistance et récupération du RUN

Le seul checkpoint est `output/gscmp/<run_id>/state.json`, mis à jour par
l’orchestrateur. Il comprend identité, racine, accords applicables, phase,
mode retenu et preuve de sa demande s’il s’agit du mode `référentiel`,
diagnostic initial et plan de couverture, sessions et jobs, réservations,
lot courant, fichiers touchés, validations, preuves, décisions attendues, dernier jalon prouvé,
`terminal_gate`, prochaine action et horodatage. Une identité native inconnue
reste `null` ; aucun secret n’est enregistré.

Les sous-jobs conservent ce même état parent. À la reprise, réconcilier
OpenSpec, le pilotage, ses événements natifs, réservations, accords et fichiers avant de
reprendre le premier jalon non prouvé. Ne pas créer un nouveau RUN ou
dupliquer une capacité ou un change pour masquer une interruption.

En cas d'attente, d'interruption ou d'incident, appliquer la récupération
définie par `PROTOCOLE_PILOTAGE`. Réconcilier les effets avant une reprise ;
ne rejouer aucune écriture observée ni permission consommée.

Une attente opérationnelle ne constitue pas à elle seule un blocage terminal.
Une récupération échouée, un risque de sécurité, un effet hors périmètre ou
une décision indispensable manquante exige un bilan `BLOQUÉ` documenté.
Pendant une attente, appliquer le suivi et les pauses interruptibles du
protocole ; ne pas avancer une opération dépendant d’une validation humaine. Aucun checkpoint ne crée de réveil automatique.

## 7. Clôture spécifique à la préparation, sans code

Appliquer les validations et critères des sections 8 et 9 de GSCM.
`TERMINÉ` signifie couverture documentaire démontrée par les spécifications
et deltas cohérents et tous les travaux nécessaires préparés, ou absence
de travail à préparer justifiée, sans implémentation. Il n’exige ni disparition
des changes actifs, ni cases de développement cochées, ni archivage, ni absence
globale de travail de développement restant.

Une clôture réussie avec zéro change créé est possible, y compris sans
aucune modification OpenSpec. Distinguer couverture initiale complète,
écarts démontrés traités et couverture partiellement non vérifiable ; cette
dernière ne permet pas une clôture globale réussie. Rapporter séparément
les nombres de changes réutilisés, complétés et créés, y compris les zéros,
et vérifier la conservation de `openspec/specs/` en mode `couverture`.

Contrôler `PLAN.md`, `COUVERTURE.md` et `BILAN.md`, les validations réelles,
les fichiers autorisés, les archives préservées et les décisions restantes.
Les tâches des contrats de travail sont les travaux de spécification et de
préparation ; ne pas les confondre avec les tâches de développement futures.

Clôturer le seul RUN selon `PROTOCOLE_PILOTAGE`, avec les preuves des
critères métier, des rapports et de la libération des ressources concernées.
Sans écriture nécessaire, justifier l'absence de publication de changes ;
ne pas inventer de job ni de modification pour satisfaire un contrôleur.
Une incompatibilité de clôture est signalée sans faux change ni fausse réussite.
Préserver l'infrastructure et les ressources utilisées par d'autres sessions.

Restituer le bilan global et recommander ACSMP pour un audit ultérieur,
sans le lancer. Préciser qu’ACSMP analyse les spécifications ; une future
implémentation exigera un mandat distinct ISMP ou SCMP, par exemple.
Arrêter la session après cette restitution. En cas de couverture incomplète
ou de clôture impossible, conserver un point de reprise factuel sans
annoncer une réussite ni un pilotage actif après son interruption.

---
Version : <VERSION>
