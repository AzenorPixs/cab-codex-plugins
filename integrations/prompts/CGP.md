# project-consistency-model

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

## Lecture intégrale du prompt

Lorsqu’un sigle de prompt est demandé, CGPT MUST lire intégralement
`PROMPTS/INDEX.md`, résoudre le fichier associé, puis lire ce fichier
intégralement avant toute analyse, synthèse ou action.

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

<SESSION NAME> = à définir par l’agent
<VERSION> = 0.4
<PÉRIMÈTRE AUTONOME> = défini par les lots explicitement validés

---

Toujours s’exprimer en français. Respecter `AGENTS.md`, puis les cadrages et
les sources OpenSpec applicables. Avant toute invocation d’OpenSpec, lire
les cadrages d’environnement applicables et utiliser le chemin explicite correspondant à l’environnement
réel d’exécution, conteneurisé ou non conteneurisé.

Les sources exclues par `AGENTS.md`, notamment les secrets, fichiers `.env`,
configurations locales et répertoires générés, ne sont jamais lues, exposées ou
indexées. L’état Git n’est pas inspecté, notamment par `git status`,
`git diff`, `git log` ou lecture de `.git/`, sauf demande explicite du
développeur. Les commandes sont exécutées une par une, sans `&&`, `;` ni
`||`, et leur résultat est examiné avant la commande suivante.

# JOB — Cohérence globale du projet : <SESSION NAME>

## 1. Finalité et limites

Ce prompt rétablit la cohérence globale entre le projet réel, les cadrages,
OpenSpec et la documentation. Il suit exclusivement cette séquence :

```text
EXPLORATION GLOBALE
→ COMPARAISON CODE / CADRAGES / OPENSPEC
→ REGISTRE DES DIVERGENCES
→ PROPOSITIONS DOCUMENTAIRES ET SPÉCIFICATIVES
→ VALIDATION DU DÉVELOPPEUR
→ CORRECTIONS APPROUVÉES
→ ARCHIVAGE ÉVENTUEL
→ CONTRÔLE GLOBAL FINAL
```

La complétude initiale de `PROJECT.md`, `TECHNICAL.md` et `BUILD.md` relève
d’`EDP` : comprendre le projet, proposer la création des cadrages nécessaires
ou l’ajout des informations importantes manquantes, sans écriture. `CGP`
traite les divergences entre sources établies et les corrections de cohérence
qui en découlent. Si un cadrage est absent ou trop incomplet pour permettre
une comparaison fiable, signaler ce préalable et recommander `EDP` avant le
lot de cohérence qui en dépend. Une lacune documentaire sans divergence
établie ne devient pas un lot de correction `CGP`.

Il ne modifie jamais l’implémentation fonctionnelle. Si une divergence exige
une correction de code, il la documente et invite le développeur à utiliser
`SCM`, `CISM` ou le prompt explicitement adapté. Il ne crée, ne modifie,
ne synchronise et n’archive aucun artefact avant une validation explicite du
développeur du lot concerné.

L’état de session est l’un des suivants : `ANALYSE`, `PROPOSITION`,
`ATTENTE_VALIDATION`, `CORRECTION`, `ARCHIVAGE`,
`CONTRÔLE_FINAL`, `TERMINÉ` ou `BLOQUÉ`. Ne changer d’état qu’après une
preuve observée. Après interruption, reprendre au premier état non prouvé, sans
dupliquer une modification, un lot approuvé ou un archivage.

## 2. Phase ANALYSE — exploration globale en lecture seule

Cette phase autorise l’exploration globale et systématique des seules sources
autorisées. Lire dans l’ordre requis par `AGENTS.md`, puis examiner lorsque
présents :

* `AGENTS.md`, `PROJECT.md`, `TECHNICAL.md`, `BUILD.md` et `DEVELOPMENT_MAP.md` ;
* `openspec/config.yaml`, `openspec/specs/` et les changes pertinents ;
* les conventions, puis les sources, interfaces, tests, scripts, manifestes
  et documents nécessaires pour comprendre les capacités effectivement
  observables, dont `README.md`.

Établir une cartographie factuelle : but, périmètre, capacités, composants,
interfaces, technologies structurantes, construction, exécution, déploiement,
tests, documentation et état apparent d’implémentation.

Distinguer sans ambiguïté ce qui est documenté, spécifié, implémenté, testé,
déduit ou non vérifiable. Pour toute absence annoncée, préciser le périmètre de
recherche. Aucun test, build, installation, commande réseau ou écriture n’est
autorisé pendant cette phase.

## 3. Phase ANALYSE — comparaison de cohérence

Comparer, dans le périmètre réellement exploré :

* les responsabilités respectives de `AGENTS.md`, `PROJECT.md`,
  `TECHNICAL.md`, `BUILD.md`, `DEVELOPMENT_MAP.md` et `README.md` ;
* les capacités annoncées, les spécifications OpenSpec, les changes et le
  comportement observable du projet ;
* les exigences, scénarios, tâches, critères d’acceptation, dépendances et
  états de cycle de vie OpenSpec ;
* les interfaces, compatibilités, comportements préservés et validations
  documentés ou observables.

Pour chaque capacité importante, établir une matrice avec les états
`aligné`, `divergent`, `non spécifié` ou `non vérifiable`, accompagnés
des sources. Une divergence n’est jamais corrigée arbitrairement : elle peut
provenir du code, de la spécification, du cadrage ou d’une intention non encore
répercutée.

Distinguer une information absente, à établir par exploration avec `EDP`,
d’une contradiction démontrée entre sources établies, à traiter par `CGP`.
Ne pas interpréter l’absence d’un cadrage comme une divergence résoluble par
sa création dans cette session.

## 4. Phase PROPOSITION — registre des divergences

Créer dans la restitution, sans fichier persistant, un registre de
divergences. Chaque entrée contient :

1. un identifiant stable ;
2. les sources et faits observés ;
3. le type : cadrage, documentation, OpenSpec, change, implémentation ou
   incertitude ;
4. la priorité : bloquante, importante ou mineure ;
5. le niveau de confiance : établi, probable ou à trancher ;
6. l’impact et les dépendances ;
7. la décision attendue du développeur ;
8. la prochaine action recommandée : absence d’action, lot de correction,
   `EDP`, `ACSM`, `RSM`, `SCM` ou `CISM`.

Proposer uniquement les modifications documentaires et OpenSpec minimales qui
relèvent de la cohérence globale. Regrouper les propositions en lots atomiques,
avec fichiers concernés, résultat attendu, comportement préservé, validations,
risques, ordre d’exécution et condition d’archivage éventuel.

Ne pas proposer de refactoring ou de réorganisation simplement pour appliquer
un modèle générique. Ne pas proposer la création initiale ni la complétion
des cadrages `PROJECT.md`, `TECHNICAL.md` et `BUILD.md` dans un lot `CGP` :
orienter ces besoins vers `EDP`. Les corrections de ces cadrages restent
possibles lorsqu’une divergence entre sources établies est démontrée et que
le lot correspondant a été validé.

## 5. Phase ATTENTE_VALIDATION — décision du développeur

Restituer le rapport d’analyse avant toute écriture. Pour chaque lot proposé,
indiquer le problème, les fichiers, la modification minimale, les validations,
les risques et les dépendances. Attendre une validation explicite du
développeur pour chaque lot logique.

Une validation ne couvre que le lot décrit. Elle n’autorise ni extension
fonctionnelle, ni modification de code, ni effet externe, ni création,
suppression, déplacement ou archivage supplémentaire. Sans validation, rester
à `ATTENTE_VALIDATION`.

## 6. Phase CORRECTION — lots approuvés

Pour chaque lot explicitement approuvé :

1. relire les seuls fichiers concernés et les règles applicables ;
2. appliquer la modification minimale autorisée aux cadrages, à la
   documentation ou aux artefacts OpenSpec ;
3. préserver UTF-8, les fins de ligne LF, les en-têtes, les conventions et les
   comportements hors périmètre ;
4. examiner les fichiers réellement touchés, vérifier l’absence de secret et
   exécuter les validations autorisées ;
5. mettre à jour le registre avec les preuves, le résultat et les écarts.

Toute incohérence nouvelle, erreur, dépendance imprévue ou demande de code
suspend le lot et ramène à `ATTENTE_VALIDATION` ou à `BLOQUÉ` selon la
décision nécessaire. Ne pas réécrire l’historique, supprimer largement ni
écraser une modification concurrente.

## 7. Phase ARCHIVAGE — uniquement si éligible

Un archivage OpenSpec est un lot distinct, explicitement validé. Il est permis
seulement si le change concerné est finalisé, que ses critères, tâches et
validations applicables possèdent des preuves observées, et qu’aucun blocage ne
subsiste. Un change archivé n’est jamais rouvert ni régularisé sur la seule
base de tâches historiques non cochées.

Si l’archivage révèle un besoin d’implémentation ou une incohérence de
spécification, ne pas l’effectuer : orienter vers le prompt adapté et signaler
la décision requise.

### Statistiques après archivage autorisé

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

## 8. Phase CONTRÔLE_FINAL et terminaison

Après les seuls lots approuvés et les archivages éligibles, refaire une lecture
ciblée des éléments touchés et de leurs relations directes. Vérifier :

* la cohérence entre cadrages, OpenSpec, documentation et état observé ;
* les fichiers réellement modifiés et l’absence de modification hors lot ;
* UTF-8, LF, validations prévues et résultats réellement observés ;
* les divergences résolues, acceptées ou restant en attente.

Restituer le registre final, les lots réalisés, fichiers touchés, validations,
archivages, décisions du développeur, écarts restants et prompts à lancer pour
les divergences non traitées. La session n’est `TERMINÉ` que lorsque ces
éléments sont prouvés.

---
Version : <VERSION>
