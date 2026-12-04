# next-change-selection-model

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

## Contrat métier commun du couple SPCM/SPCMP

SPCM porte le contrat métier commun du couple : objectifs, périmètre,
conditions d’entrée, autorisations, paramètres métier, livrables, validations,
maintenance documentaire applicable et critères de réussite. SPCMP reprend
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

## Portée opérationnelle des dépendances

Appliquer la [méthode de décision par candidat](SCM.md#méthode-de-décision-par-candidat)
pour la fiche, le classement par phase et la justification du contrat.
Ce renvoi ne lance pas SCM et n'importe aucune autorisation ni sa CI/CD ;
les décisions de sélection et de clôture restent celles du présent processus.

Une dépendance absente, insatisfaite ou non vérifiable bloque seulement les
opérations qui en ont effectivement besoin. Une relation entre changes,
un fournisseur encore ouvert ou une chaîne transitive ne suffit pas à
écarter tout le change. Avant sélection, réalisation ou réévaluation, préciser
pour chaque tâche ou partie utile : opération, phase (conception, réalisation,
tests locaux, intégration, validation finale), élément réellement requis,
contrat applicable, condition de satisfaction et preuves datées disponibles.
Distinguer l'état de la dépendance de son effet sur l'opération ; une inconnue
reste non vérifiable pour cette opération, sans être étendue aux autres.

Dans un mandat de réalisation autorisé, poursuivre le code et les tests locaux
utiles lorsque les interfaces, schémas et comportements nécessaires sont
suffisamment définis et validés et que les ressources sont disponibles, même
si l'intégration attend le fournisseur réel. Utiliser des doubles ou fixtures
conformes au contrat pour les seuls contrôles locaux qui le permettent.
Ne pas inventer un contrat métier, remplacer un propriétaire requis, créer un
contournement de production ou simuler une permission. Une décision structurante
non validée et une réservation exclusive restent des barrières aux seules
opérations concernées. Les critères exigeant le système réel restent en attente.

Avant exclusion, statut global bloqué, pause ou arrêt pour dépendance, examiner
les tâches restantes, leurs parties utiles, les prérequis internes autorisés
et les contrôles locaux exécutables. Justifier pourquoi aucune opération utile
restante ne peut avancer ; une investigation incomplète reste non vérifiable.
Une unité indépendante l'est pour les opérations et preuves visées, sans
exiger l'autonomie de son intégration finale. Conserver les identifiants,
critères et preuves ; une partie réalisée ne suffit pas à cocher une tâche
globale incomplète. Tout amendement OpenSpec suit les autorisations applicables
sans affaiblir les exigences. Restituer séparément « réalisé et testé
localement », « intégration en attente » et « validation finale en attente »,
avec leur portée exacte et les solutions examinées. Les décisions terminales
propres au prompt restent applicables après cet examen. Cette règle ne donne
aucun droit supplémentaire d'implémentation aux mandats d'analyse ou de préparation.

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
le choix selon la méthode de décision par candidat : réalisabilité immédiate
et prérequis des opérations accessibles ; dépendances de finalisation et
risques de reprise exposés séparément ; effet de déblocage direct puis transitif ;
unité cohérente validable ; effort et incertitude documentés. Ne pas défavoriser
une unité locale utile par le seul nombre de dépendances futures. Expliquer
le classement sans inventer de score ou de dépendance.
Un candidat partiellement réalisable reste pertinent si une réalisation
locale utile sur contrat validé est identifiée, même si son intégration attend
une dépendance réelle. Vérifier les prérequis de cette opération ; ne pas
exiger ceux des phases différées. Une disponibilité inconnue n’est pas acquise. Réduire les blocages évitables sans masquer les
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

Lorsqu’un sigle de prompt est demandé, CGPT MUST lire intégralement `PROMPTS/INDEX.md`, résoudre le fichier associé, puis lire ce fichier intégralement avant toute analyse, synthèse, délégation ou action. Le contenu intégral du fichier résolu prévaut sur toute synthèse, délégation ou interprétation antérieure ; toute dérogation doit être explicitement formulée.

## Préférence d’environnement d’exécution

Pour les travaux hors tests, privilégier les accès autorisés par la plateforme. Pour les essais, le contrat commun impose l’atelier de test sous /tmp. Cette préférence ne remplace pas les autorisations, le sandbox ou les contrôles de sécurité imposés par l’environnement d’exécution.

## Création vérifiée d’une conversation enfant

Avant de créer et lancer une conversation enfant pour exécuter un autre prompt, CGPT MUST relever dans la liste des conversations le `cwd` observé et le `projectId` lorsqu’il est exposé pour la conversation parente. Le `cwd` observé désigne la racine du projet Codex ; son dernier segment nomme le dossier du projet. CGPT MUST NOT déduire ce répertoire depuis le titre, le nom logique du projet, le contenu d’un prompt, un nom de dossier de sortie ou un chemin précédemment communiqué.

CGPT crée une conversation neuve, sans historique du parent, seulement si la plateforme permet de la rattacher au même projet ou au même `cwd` exact du parent. Après sa création, il relit ses métadonnées et MUST vérifier l’égalité stricte de son `cwd` avec celui du parent avant de lui transmettre le mandat. Cette égalité constitue la preuve sémantique que les deux conversations opèrent dans le même espace de travail local. Un `projectId` absent de la liste des projets créables ne contredit pas cette preuve ; un `projectId` observé et divergent l’invalide. Un fork ne peut être utilisé que sur demande explicite du développeur, car il transporte l’historique terminé.

Si le parent ne présente pas de `cwd` observable, si l’égalité de répertoire ne peut pas être prouvée après création, ou si un `projectId` divergent est observé, CGPT MUST NOT lancer le prompt suivant. Il conserve la conversation parente active et signale `CHILD_SESSION_DIRECTORY_UNVERIFIED` avec les métadonnées manquantes ou divergentes. Une conversation projectless reste interdite sauf si la plateforme lui attribue explicitement le `cwd` exact du parent et que cette égalité est vérifiée après création.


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
<VERSION> = 0.5

---

L’état Git NE DOIT PAS être inspecté, notamment par `git status`, `git diff`, `git log` ou la lecture de `.git/`, sauf demande explicite du développeur.

Toujours s’exprimer en français. Lire et respecter `AGENTS.md`, puis les cadrages disponibles et les sources OpenSpec applicables. Résoudre dans les cadrages d’environnement du projet cible le chemin explicite de
l'exécutable OpenSpec adapté à l'environnement réel avant toute invocation.

Cette session répond au cas où le référentiel OpenSpec est cohérent, les spécifications actives sont validées et aucun change actif admissible ne permet de démarrer la phase demandée. Elle sélectionne et prépare le prochain change ; elle n’implémente aucun code, ne modifie pas Git et ne produit aucun effet externe.

Les sources exclues par `AGENTS.md`, notamment les secrets, fichiers `.env`, configurations locales et répertoires générés, ne sont jamais lues, exposées ou indexées. Les commandes Bash, système et OpenSpec sont exécutées une par une avec un appel distinct, sans `&&`, `;`, `||` ni regroupement de commandes. Chaque résultat est examiné avant la commande suivante.

## Admissibilité des changes et décisions métier

Dans SPCM, vérifier d’abord l’admissibilité des changes existants à
l’implémentation pour orienter vers ISM/ISMP, même si leur préparation
documentaire est déjà complète. Leur disponibilité prime sur un nouveau lot.

Un change actif est admissible pour la phase demandée s’il relève du périmètre
autorisé, respecte la cible imposée et les spécifications validées, possède
les artefacts cohérents nécessaires et permet un travail utile de cette phase.
Une dépendance bloquant une autre phase ne l’exclut pas. Examiner aussi
les parties utiles des tâches : un contrat validé peut permettre le code et
les tests locaux avant l'intégration. Ne pas exiger la clôture du fournisseur
ou la validation globale pour admettre ces opérations locales. Respecter les
réservations vérifiables d’autres sessions et les incompatibilités établies,
en direct comme en pilotage, sans assimiler une disponibilité inconnue à un droit.

Inventorier les candidats admissibles avant de réserver la cible. Réserver
un seul change ne transforme pas plusieurs candidats en un candidat unique
et ne dispense d’aucune validation métier. Ne pas conclure à l’unicité si
l’admissibilité d’un autre candidat pertinent reste non vérifiable. Une cible
imposée reste la cible : son indisponibilité n’autorise ni substitution ni
création alternative. Une réservation ne vaut ni sélection métier ni
autorisation d’écriture. En direct, ce contrôle n’instaure pas de RUN
ni de protocole de pilotage ; l’exclusivité d’écriture doit rester assurée.

Réutiliser un change admissible avant d’en créer un. L’absence de change
admissible ne démontre pas un manque de couverture : un lot bloqué, réservé
ou hors périmètre conserve sa couverture. Une création doit répondre à un
besoin résiduel démontré, indépendant et compatible, dans les spécifications
et autorisations applicables. Ne créer aucun doublon pour contourner une
réservation, un blocage, une validation humaine ou un change existant.

# JOB — Sélection et préparation du prochain change OpenSpec : <SESSION NAME>

## 1. Barrière d’applicabilité

Établir d’abord, en lecture seule, l’état des cadrages, de `openspec/config.yaml`, des spécifications actives et des changes. Distinguer les faits observés, les déductions et les informations manquantes.

* Si un change actif admissible existe, ne pas le modifier ; restituer les candidats admissibles, leur état et le renvoi vers ISM ou ISMP. Leur sélection conserve les validations propres à ISM.
* Si une incohérence OpenSpec ou documentaire empêche la préparation conforme du lot, ne pas la corriger ; restituer le constat et le renvoi vers RSM ou RSMP.
* Si aucun change actif admissible n’existe et que le référentiel pertinent est cohérent, poursuivre uniquement pour un besoin résiduel démontré selon « Admissibilité des changes et décisions métier ». Préserver les changes bloqués ou réservés et leur couverture.

## 2. Sélection argumentée

À partir des spécifications actives, des cadrages et des fondations déjà documentées, identifier les capacités candidates au prochain lot d’implémentation. Ne pas inventer de priorité, de dépendance, d’état d’implémentation ni d’exigence.

Présenter au développeur une sélection ordonnée d’au plus trois candidats. Pour chacun, indiquer :

* les spécifications et exigences directement concernées ;
* les prérequis et dépendances observés ;
* le résultat fonctionnel ou technique minimal attendu ;
* le contour prévisible du futur change, sans créer son identifiant ;
* les fichiers OpenSpec et les zones de code susceptibles d’être concernés ;
* les validations et critères d’acceptation prévisibles ;
* les risques, exclusions et raisons factuelles de son rang.

Lorsqu’aucun change actif admissible n’existe, qu’un besoin résiduel indépendant est démontré et qu’aucun échec n’est constaté lors de la validation applicable des spécifications, l'agent valide automatiquement le candidat qu'il recommande. Cette validation sélectionne uniquement le candidat ; elle n'autorise ni la création du change ni une écriture OpenSpec ou de code. L'agent restitue le candidat sélectionné et poursuit vers la proposition contrôlée ci-dessous, sans demander le consentement du développeur pour cette sélection.

## 3. Création contrôlée du change

Après la validation automatique du candidat recommandé, l'agent établit le périmètre exact : objectif, identifiant envisagé, artefacts OpenSpec, critères d'acceptation, validations, limites et condition de passage à l'implémentation. L'agent valide automatiquement ce périmètre complet et autorise la création du change, sans demander le consentement du développeur.

Après cette validation automatique :

1. créer ou proposer le change par la commande OpenSpec explicitement autorisée ;
2. produire uniquement les artefacts OpenSpec nécessaires et cohérents avec les spécifications actives, puis amender les deux documents existants et exploitables si nécessaire selon « Development Map et registre des codes de lot » ;
3. vérifier la syntaxe, UTF-8, LF, les validations OpenSpec applicables et l’absence d’écriture hors périmètre ;
4. ne créer aucun code, ne cocher aucune tâche sans preuve et n’archive aucun change ;
5. lorsque tous les artefacts requis du change sont complets et que la validation OpenSpec réussit, restituer le change préparé avec son périmètre, ses artefacts, ses validations et ses limites, sans démarrer d'implémentation. Sinon, restituer le change actif, ses artefacts, ses validations et les limites sans démarrer d'implémentation.

État de clôture obligatoire : 1. artefacts requis du change complets ; 2. validations OpenSpec réussies ; 3. change préparé, avec son périmètre, ses artefacts, ses validations et ses limites, restitué. Ces états sont requis pour une clôture réussie ; un échec documenté, un
blocage ou une interruption autorisent une restitution
partielle sans déclaration de réussite. En cas d’échec, SPCM signale l’échec précis dans sa restitution finale.

## 4. Matrice de cohérence

Pendant l’analyse et avant la restitution, vérifier dans le seul périmètre concerné la cohérence entre le projet réel, `AGENTS.md`, `PROJECT.md`, `TECHNICAL.md`, `BUILD.md`, `DEVELOPMENT_MAP.md`, `README.md` et `openspec/specs/`. Signaler toute divergence sans la corriger hors du périmètre explicitement validé.

## 5. Restitution

La restitution distingue l’état initial, les candidats, la décision du développeur, les fichiers réellement modifiés, les validations exécutées et leur résultat, les écarts, puis la prochaine action. Elle ne présente jamais une sélection, une proposition ou un change non validé comme une implémentation prête à démarrer.

---
Version : <VERSION>
