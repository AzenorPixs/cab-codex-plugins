# iterative-specifications-cycle-model

Version : 0.0.3

## CAB obligatoire et coordination autonome

Appliquer [SESSION_COORDINATION.md](SESSION_COORDINATION.md), version 1.7,
fournie avec le protocole CAB. CAB distribué est obligatoire
pour cette session sur tout projet ; aucun protocole alternatif n’est implicite.
Charger le contrat actif, vérifier ses capacités et obtenir le rattachement réel
projet/session/RUN avant codage. Une lecture du contrat ne prouve pas l’activation.
Le mode est direct : l’agent réalise lui-même le mandat et possède la coordination,
sans orchestrateur fictif ni démarrage OpenCode. Le rattachement et la clôture
suivent le profil direct CAB pris en charge pour cet agent.
Cette branche prévaut sur les procédures unitaires historiques ci-dessous, qui
restent limitées aux RUN anciens non migrés. Les critères métier, réservations,
permissions et décisions réservées au développeur restent applicables.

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

## Contrat métier commun du couple CISM/CISMP

CISM porte le contrat métier commun du couple : objectifs, périmètre,
conditions d’entrée, autorisations, paramètres métier, livrables, validations,
maintenance documentaire applicable et critères de réussite. CISMP reprend
ce contrat et adapte uniquement son exécution au pilotage. En direct, l’agent
réalise lui-même le travail autorisé ; aucune délégation de pilotage n’est implicite.

## Visibilité des sessions directes dans CAB

Rattacher le RUN et la véritable session native selon le profil direct CAB
distribué, puis vérifier le reçu et la visibilité disponibles. Pour Codex,
appliquer le parcours direct de `runtime-collection.md` du skill SGS actif ;
pour un autre agent, vérifier une interface CAB explicitement prise en charge.
Conserver la liaison pour la reprise et appliquer sa clôture éligible au seul
RUN. Une identité ou capacité essentielle absente suit l’exception de prévol
du contrat commun ; aucun codage hors CAB ni identité inventée n’est admis.
L’échec du seul agrégat global SGS reste non bloquant pour une session CAB
effectivement rattachée. Aucun pilotage OpenCode n’est déduit du mode direct.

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

## Portée opérationnelle des dépendances

Appliquer la [méthode de décision par candidat](SCM.md#méthode-de-décision-par-candidat)
pour la fiche, le classement par phase et la justification du contrat.
Ce renvoi ne lance pas SCM et n'importe aucune autorisation ni sa CI/CD ;
les décisions de sélection et de clôture restent celles du présent processus.

Appliquer aussi la [recherche avant absence de candidat](CISM.md#recherche-avant-de-conclure-à-labsence-de-candidat).
Avant adoption d’une cible, les candidats empêchés conduisent à élargir la
sélection, pas à demander une pause ou un arrêt après une simple présélection.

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

## Qualification argumentée de la nécessité des dépendances

Ce contrat s'applique à CISM/CISMP, ISM/ISMP et à leur codeur ACSP,
y compris aux sous-jobs autorisés de CISM/CISMP. Sous SCMP, ACSP utilise
l'analyse opérationnelle et la terminologie du parent sans importer les trois
qualifications. Ce contrat ne s'étend pas à SCM/SCMP ni aux autres prompts
autonomes et n'accorde aucun droit supplémentaire.

Avant d'écarter un candidat, de réaliser une opération dépendante ou de
conclure au blocage global, qualifier chaque dépendance pertinente pour la
tâche ou partie utile, l'opération et la phase considérées. Conserver séparément
son état de satisfaction observé ; la qualification ne rend pas disponible
une ressource absente et ne retire pas un prérequis du change.

| Qualification | Décision pour l'opération considérée |
|---|---|
| `OBLIGATOIRE MAINTENANT` | Le critère consomme réellement le prérequis : s'il n'est pas satisfait, reporter cette opération et examiner les autres travaux possibles. |
| `DIFFÉRABLE` | Le prérequis n'est pas nécessaire maintenant : poursuivre le travail utile et vérifiable autorisé, avec contrats établis et risques de reprise limités et réversibles ; conserver les contrôles différés et la condition de réexamen. |
| `À DÉTERMINER` | Les sources sont insuffisantes ou contradictoires : mener une investigation ciblée et obtenir la décision indispensable, sans présumer satisfaction, faisabilité ou autorisation ; poursuivre les autres travaux autorisés. |

Établir le besoin concret et le critère qui consomme la dépendance, les
interfaces, schémas, comportements et données validés, les contrôles locaux
pertinents et les risques de reprise. Une relation entre changes, un titre
de tâche, un fichier présent ou un test simulé ne suffit pas à décider.
Donner une justification technique synthétique, avec sources datées et limites,
sans score arbitraire. Ne jamais rendre différable une obligation explicite
avant cette phase, inventer un contrat métier, simuler une permission ou
contourner une réservation. Un effet irréversible ou un risque non autorisé
suspend la seule opération concernée et impose la décision nécessaire.

Dans la conversation, le checkpoint ou le suivi déjà autorisé, consigner :
cible (change, tâche ou partie utile), opération/phase, dépendance exacte et
état observé, qualification et justification, sources datées, livrable permis,
contrôles exécutables et différés, risques et retour possible, événement de
réexamen et condition vérifiable attendue. Conserver l'historique daté.
Réévaluer avant la consommation réelle, à la reprise et après changement de
contrat, preuve ou périmètre. Un report local n'est ni une permission permanente
ni une suppression du prérequis ; ne pas inventer une obligation future absente
des critères. Ne pas instaurer de boucle d'attente ou de surveillance.

Un service peut être différable pour le code et les tests locaux sur contrat
validé et obligatoire maintenant pour l'intégration réelle. Conserver les
preuves locales sans cocher une tâche globale incomplète ni annoncer une
intégration ou un archivage réussi. Avant pause, arrêt ou blocage global pour
dépendance, examiner toutes les opérations et parties utiles restantes,
justifier leurs empêchements et appliquer les décisions terminales propres
au prompt après épuisement du travail autorisé.

En direct, l'agent apprécie la nécessité dans son mandat ; les décisions
métier, architecturales ou de sécurité réservées restent soumises au développeur.
Conserver ce contrat dans les sous-jobs autorisés du cycle sans lancer une
autre session ni modifier le contrat d'un prompt autonome.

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
Sous mandat autonome CAB, le codeur réalise ces amendements inclus dans son
cadrage sans validation intermédiaire ; le parent examine les preuves à la revue
finale et ne rédige pas les livrables à sa place. La procédure unitaire par fichier
reste limitée aux profils historiques non migrés.
Les deux chemins sont des ressources partagées : vérifier les réservations,
sérialiser les écritures concurrentes et relire leur état juste avant édition
sans écraser les apports des autres sessions.

Vérifier la cohérence entre cartographie, registre et artefacts réellement
présents, les liens, les diagrammes affectés, UTF-8/LF et l’absence de doublons.
Une absence de changement nécessaire entraîne aucune écriture, même de date.
Après chacun de ces événements, effectuer et vérifier les amendements
nécessaires avant l’unité métier suivante ou la restitution finale.
Le codeur autonome réalise les amendements couverts avant cette unité métier.
Les mandats documentaires distincts ne concernent que les profils historiques.
Pour une clôture de blocage,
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

## Autorisation des tests PostgreSQL

Les tests PostgreSQL sont totalement autorisés. Les valeurs d'accès de la
base PostgreSQL sont indiquées dans les cadrages d’environnement applicables.

Cette autorisation couvre le chargement des variables d'accès nécessaires par
le seul processus qui réalise les tests, sans nouvelle validation du
développeur. Les valeurs secrètes restent dans le processus de test : ne
jamais les lire avec un outil d'agent, les transmettre au modèle, les afficher,
les journaliser ou les copier dans un prompt, un état de reprise, un rapport
ou les sources. Les permissions techniques applicables restent requises.

## Lecture intégrale du prompt

Lorsqu’un sigle de prompt est demandé, CGPT MUST lire intégralement `PROMPTS/INDEX.md`, résoudre le fichier associé, puis lire ce fichier intégralement avant toute analyse, synthèse ou action. Le contenu intégral du fichier résolu prévaut sur toute synthèse ou interprétation antérieure.

## Préférence d’environnement d’exécution

Pour les travaux hors tests, privilégier les accès autorisés par la plateforme. Pour les essais, le contrat commun impose l’atelier de test sous /tmp. Cette préférence ne remplace pas les autorisations, le sandbox ou les contrôles de sécurité imposés par l’environnement d’exécution.

## Périmètre du commit CI/CD explicitement demandé

Inclure uniquement les fichiers du mandat validés et indexés par CAB pour cette
session. Appliquer [SESSION_COORDINATION.md](SESSION_COORDINATION.md).

## Git sur demande explicite

Sans demande de livraison, conserver les modifications locales et libérer
les réservations après contrôle. Sinon appliquer le parcours CAB autorisé
de [SESSION_COORDINATION.md](SESSION_COORDINATION.md).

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
<VERSION> = 0.13
---

Les inspections Git autorisées passent exclusivement par CAB.

Toujours s’exprimer en français. Lire et respecter `AGENTS.md`, puis les cadrages disponibles et les sources OpenSpec applicables. Avant toute invocation d’OpenSpec, lire les cadrages d’environnement applicables et employer le chemin explicite prévu pour l’environnement réel d’exécution : conteneurisé ou non conteneurisé.

Les sources exclues par `AGENTS.md`, notamment les secrets, fichiers `.env`, configurations locales et répertoires générés, ne sont jamais lues ou exposées. Les commandes Bash, système et OpenSpec sont exécutées une par une avec un appel distinct, sans `&&`, `;`, `||` ni regroupement de commandes. Chaque résultat est examiné avant la commande suivante.

## Admissibilité des changes et décisions métier

### Condition d’entrée en réalisation : une unité, pas un change archivable

Retenir un change dès qu’au moins une tâche ou partie utile possède un résultat
concret, un contrat validé, des prérequis actuels vérifiés et des contrôles
locaux exécutables. L’archivabilité du change entier n’est jamais une condition
d’admissibilité, de réservation ou de premier mandat de réalisation. Ne pas
ajouter le filtre « terminer puis archiver un change dans cette invocation »,
même si le cycle prévoit un archivage ultérieur ou se limite à un change.

| Constat vérifié | Décision attendue |
|---|---|
| Une unité locale utile est réalisable ; intégration ou autres tâches bloquées | Retenir le candidat, réaliser et valider l’unité ; laisser le reste ouvert |
| Une vérification locale autorisée peut lever l’inconnue | Effectuer cette vérification sans demander au développeur la permission d’examiner |
| Un détail technique interne reste à choisir dans les contrats adoptés | L’agent direct ou l’orchestrateur choisit, justifie et vérifie ; pas d’arbitrage métier supplémentaire |
| Une décision métier ou de contrat public est réellement réservée | Citer la source qui la réserve, proposer une décision concrète et isoler les opérations empêchées |
| Aucune unité utile ne peut avancer | Justifier les prérequis actuels empêchant chaque unité, sans invoquer seulement l’impossibilité d’archiver |

La validation d’une unité constitue une progression effective même si une tâche
globale reste non cochée et le change ouvert. La réussite locale, la fin de
l’invocation, la réussite globale du change et son archivage sont des faits
séparés. Ne pas les confondre pour refuser de commencer.

Appliquer « Qualification argumentée de la nécessité des dépendances » avant
d'exclure un candidat : apprécier les besoins de chaque opération locale et
de chaque phase, sans exiger les prérequis des seules phases différées.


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

# JOB — Cycle itératif des spécifications OpenSpec : <SESSION NAME>

## 1. Objet et états

Cette session applique de manière itérative les trois sous-jobs suivants :

1. `JOB 1 — SPCM` : sélectionner et préparer un unique prochain change ;
2. `JOB 2 — ISM` : réaliser les unités accessibles, les valider et les prouver ; cocher les seules tâches satisfaites, puis archiver seulement si tous les critères du change sont prouvés ;
3. `JOB 3 — RSM` : reprendre les spécifications uniquement lorsqu’une incohérence OpenSpec ou documentaire l’exige.

L’état courant est `SÉLECTION`, `IMPLÉMENTATION`, `REPRISE`, `TERMINÉ` ou `BLOQUÉ`. Avant chaque sous-job et après toute interruption, relire l’état réel d’OpenSpec en lecture seule ; ne jamais le déduire d’un rapport antérieur.

L’agent poursuit sans validation supplémentaire dans une spécification validée et pour un unique change. Il applique le cycle par lot de tâches liées ou par tâche isolée, y compris les corrections et revalidations nécessaires dans le périmètre autorisé. Il ne commence pas l’unité suivante avant validation de l’unité courante, sauf report explicite d'une unité bloquée par une dépendance manquante vers une unité indépendante autorisée. Une correction impossible dans ce périmètre ou une incohérence exige l’arrêt ou la reprise définis ci-dessous.

## 2. Règles d’idempotence et de périmètre

* Ne traiter qu’un change OpenSpec à la fois.
* Réutiliser un change actif admissible avant toute création ; une création reste limitée à un besoin résiduel indépendant démontré selon la section dédiée, sans dupliquer un change bloqué ou réservé.
* Ne jamais cocher une tâche sans preuve observée de son achèvement.
* Ne jamais archiver un change sans preuve que toutes ses tâches, critères et validations applicables sont satisfaits.
* Ne jamais créer une évolution OpenSpec absente des spécifications validées, ni étendre le périmètre fonctionnel.
* Après une écriture ou une validation, relire le seul état concerné avant de décider l’étape suivante. Une interruption sans clôture reprend le premier état non prouvé, sans dupliquer un change, une tâche cochée ou un archivage. Une nouvelle invocation générale après clôture pour dépendances manquantes revient à `SÉLECTION` après réconciliation, sans imposer l'ancien change.
* Un test en échec suspend le passage à l’unité suivante ou l’archivage ; il entraîne d’abord une correction et une revalidation dans le périmètre autorisé. Une correction impossible dans ce périmètre, une sortie de périmètre ou un effet externe non autorisé met la session à `BLOQUÉ`, sauf le cas explicitement orienté vers `REPRISE`. Une dépendance manquante ou non vérifiable bloque uniquement les tâches concernées ; poursuivre les unités indépendantes autorisées puis demander le choix explicite entre pause et arrêt selon la section dédiée.

### Recherche avant de conclure à l’absence de candidat

Cette recherche concerne CISM/CISMP, ISM/ISMP et leurs sous-jobs de sélection
ou de préparation autorisés. ACSP la relaie uniquement sous un parent chargé
de choisir un change. Elle ne s’applique pas à SCM/SCMP, qui réalisent un
objectif déjà défini et traitent ses dépendances sans rechercher un autre objectif.

Lors d’une invocation générale où le change reste à choisir, poursuivre la
sélection tant qu’une unité utile peut être recherchée dans le périmètre
autorisé. L’échec des premiers candidats, même prioritaires, ne démontre pas
l’épuisement du projet. Une priorité indicative ordonne l’examen ; seule une
restriction explicite limite les candidats. Une limite à un change borne la
réalisation, pas le nombre de candidats examinés.

1. Obtenir une vue légère des changes actifs, des priorités impératives et des
   réservations. Réutiliser carte, index et preuves datées déjà disponibles ;
   ne pas ouvrir tous les dossiers ni développer toutes les fiches au départ.
2. Examiner progressivement les tâches et le contrat du candidat le plus
   prometteur. Dès qu’une unité utile est admissible et compatible avec les
   priorités impératives, retenir ce candidat selon l’autorité du prompt et
   démarrer la réalisation. Ne pas rechercher le meilleur candidat global,
   le plus facile à archiver ou la preuve que tous les autres sont moins bons.
3. Si ce candidat ne permet aucun travail, noter en une ligne l’obstacle actuel
   et sa source, puis examiner un autre candidat ou un prérequis débloquant.
   Élargir seulement tant qu’aucune unité admissible n’a été trouvée ; ne pas
   imposer un quota fixe de candidats ni un balayage détaillé systématique.
4. Réserver l’examen complet du périmètre au cas où l’on voudrait conclure
   qu’aucun candidat ne permet d’avancer. Un total de changes ne prouve pas
   cette conclusion ; justifier les exclusions par leurs prérequis actuels,
   avec regroupement seulement si le même motif est vérifié pour les membres.
   « Non archivable » reste un motif invalide. Un état inconnu appelle la
   vérification ciblée possible, pas une nouvelle analyse globale.

Limiter chaque compte rendu de sélection à l’unité retenue, ses critères,
les preuves déterminantes, les opérations différées et la prochaine action.
Référencer les preuves et contrats déjà chargés au lieu de les retransmettre
ou relire intégralement, sauf chargement initial exigé, source modifiée,
preuve invalidée ou perte de contexte. En pilotage, fournir le contrat stable
une fois selon le protocole puis des mandats unitaires courts avec les seules
variations nécessaires. Respecter les contrôles natifs sans inventer un second
prévol métier après chaque mandat. Ne revendiquer aucun gain de cache, de
latence ou de coût sans mesure observée.

Ne pas appliquer la clôture différée d’un change à une simple présélection.
Une fiche, une préférence ou une réservation seule ne vaut pas adoption métier.
Ne retenir pour réalisation qu’un candidat dont l’unité développable est établie.
Un checkpoint sans cible adoptée ni travail engagé reste en sélection ; son
existence, le titre du chat ou une session technique idle ne justifient aucun
choix « pause ou arrêt ». Reprendre la recherche sans rejouer les effets déjà
réconciliés. Avant une question terminale, présenter toute voie concrète de
déblocage identifiée : décision à prendre, recommandation, unité rendue possible
et validation nécessaire. Ne demander que l’arbitrage indispensable ; poursuivre
les autres investigations autorisées. Si aucun travail autorisé n’est réellement
possible après cette recherche, appliquer la décision terminale du parent avec
ce bilan, sans annoncer que le projet est achevé.

Une cible explicitement imposée ou déjà adoptée conserve ses protections : ne
pas la remplacer silencieusement. Signaler un autre candidat réalisable comme
proposition de réorientation si un nouvel accord est nécessaire. Une durée
maximale explicitement fixée reste applicable ; son échéance donne un bilan
partiel avec couverture restante, jamais la preuve que tous les changes sont
bloqués. La recherche ne lève aucune pause explicite, permission, réservation
ou limite de lecture seule, et n’autorise ni nouveau change ni propagation.

### Unités développables et autonomie dans le change

Avant de sélectionner un change pour coder, établir une fiche courte dans la
conversation ou le checkpoint déjà autorisé : tâches exactes, livrable concret,
fichiers ou composants, critères locaux, contrôles exécutables maintenant,
prérequis nécessaires à ces opérations et disponibilité des ressources.
Distinguer réalisation locale et critères différés d'intégration ou validation
finale. Les qualifications `DÉVELOPPEMENT RÉALISABLE`, `CONCEPTION À PROPOSER`,
`DÉCISION DÉVELOPPEUR` et `INTÉGRATION INDISPONIBLE` portent sur les opérations :
développement réalisable et intégration indisponible peuvent coexister pour
une même tâche. Une tâche ouverte ne prouve pas sa réalisabilité.
Pour un mandat de développement, privilégier une unité utile de code et tests
validable maintenant, puis les prérequis réalisables qui débloquent d’autres
unités. Comparer les candidats pertinents avant réservation ; ne pas choisir
un change au seul motif qu’un audit reste possible. Un audit nécessaire
prépare une unité identifiée ; si seuls des audits sont possibles, l’annoncer
et expliquer les prérequis ou décisions à lever, sans promettre du développement.

Dans le change et les spécifications validés, l’agent direct décide des détails
techniques internes, organise les unités, réalise leurs prérequis internes et
corrige les échecs sans validation métier supplémentaire. En pilotage,
l’orchestrateur prend ces décisions et valide les preuves ; le codeur exécute
les mandats et conserve les libertés accordées par le protocole. Choisir et
justifier la solution minimale compatible avec les interfaces, comportements,
dépendances techniques et critères adoptés. Une structure interne ou un détail
d’implémentation non prescrit n’est pas à lui seul une décision développeur.
Avant de demander un choix technique, rechercher la décision déjà adoptée,
les conventions et les ressources disponibles par les lectures et sondes
locales autorisées. Une mention « profil explicite » exige un profil documenté ;
elle ne réserve pas à elle seule ce choix au développeur. Pour un banc indiqué
comme Debian desktop, vérifier d’abord version, session graphique, services de
coffre et adaptateurs existants accessibles, sans installer, configurer ni
exposer de secret. Examiner un profil n’équivaut pas à l’adopter. Choisir ensuite
un profil compatible si cela relève de l’autonomie technique ; si un contrat
public ou une décision réservée reste à fixer, citer cet enjeu exact, les
résultats de l’examen et la recommandation. L’absence d’information avant une
vérification possible ne constitue pas une décision développeur indispensable.
Une sonde impossible reste non vérifiable ; ne pas inventer sa disponibilité.

Les choix métier, changements de contrats publics, nouvelles exigences,
ressources supplémentaires et extensions de périmètre restent soumis à leur
validation applicable ; présenter options, recommandation et effets précis
au lieu de seulement déclarer « décision manquante ».

Une mention historique de préparation documentaire n’annule pas un mandat
actuel explicite de réalisation. Vérifier la portée et la date des décisions
avant de la traiter comme interdiction actuelle ; une barrière normative ou
une décision explicitement réservée reste applicable. L’autonomie ne vaut
ni adoption d’un delta OpenSpec proposé ni contournement d’une permission.

Distinguer la preuve nécessaire à l’unité de réalisation de la qualification
finale ou de l’intégration d’une phase ultérieure. N’exiger une dépendance
réelle que pour les critères qui la consomment ; tester une unité autonome
sur son contrat validé, avec doubles ou fixtures si ces critères le permettent.
Ne pas créer un substitut à un propriétaire requis ni présenter une fixture
comme intégration réelle. Conserver non cochées les tâches globales incomplètes.

### Obligation de réalisation et justification d’une interruption

Une fois le change adopté, réaliser tout le travail utile accessible de ce
change jusqu’à son terme : code, gestion d’erreur, tests, corrections et
documentation nécessaires aux critères validés. Après chaque unité vérifiée,
engager la suivante sans attendre une relance du développeur. Un compte rendu,
la fin d’un mandat, une première correction réussie ou une tâche globale encore
ouverte ne constituent pas une fin de session.

L’absence d’une autre brique ne suspend que ce qui exige son exécution réelle.
Construire et tester le code consommateur sur le contrat validé, avec doubles
ou fixtures conformes lorsque adaptés. Terminer les parties locales utiles,
même si l’intégration restera à prouver. Si le contrat essentiel manque,
isoler les comportements indécidables, réaliser le reste et soumettre la
seule décision nécessaire sans inventer le contrat ni implémenter un fournisseur
hors mandat. Conserver les tâches globales non prouvées ouvertes.

Avant d’invoquer une impossibilité d’environnement, utiliser les bancs de
développement et de test déjà autorisés dans les cadrages d’environnement applicables, y compris préparation,
installation, exécution et nettoyage dans les limites de cette autorisation.
L’échec du banc local impose d’examiner les autres bancs pertinents disponibles.
Une preuve Docker/LXC peut être utile sans qualifier le profil de production.
Ne pas transformer cette limite de preuve en interdiction du test ; ne pas
étendre une restriction locale à un autre banc sans source applicable.

Une demande de pause ou d’arrêt prématuré pour dépendance MUST être précédée
d’un bilan argumenté, communiqué au développeur, contenant :

- ce qui a été réalisé et vérifié, avec références de preuves réutilisables ;
- chaque opération encore empêchée, son critère et le besoin exact consommé ;
- la brique propriétaire manquante et la preuve actuelle de l’impossibilité,
  en distinguant absence réelle, environnement et information non vérifiée ;
- les solutions examinées (partie locale, contrat, doubles, autre banc autorisé,
  prérequis interne, correction), leurs résultats et les motifs de rejet ;
- pourquoi aucune autre unité du change ne peut encore progresser, puis la
  recommandation et la condition concrète de reprise soumises au développeur.

Un blocage récupérable dans le mandat se corrige ; l’effort, le nombre de tâches,
la longueur de l’analyse ou une dépendance simplement citée ne démontrent pas
une impossibilité. Le codeur transmet ce bilan ; en pilotage l’orchestrateur
le conteste et fait poursuivre si une voie autorisée demeure. Seul le choix
explicite du développeur autorise ensuite la pause ou l’arrêt pour dépendance.
Sans réponse, suspendre les seules opérations empêchées et poursuivre les
travaux autorisés ; ne pas attendre en boucle ni s’attribuer une clôture.

L’arrêt explicite du développeur, l’échéance fixée, une permission refusée,
un effet incertain ou un risque hors mandat conservent leurs protections :
indiquer la cause et sa source, préserver les preuves et appliquer la procédure
correspondante. Ne pas les présenter comme une dépendance métier de façade.
Cette obligation ne lève ni pause existante ni réservation, n’étend pas le
périmètre du change et n’autorise aucune réussite globale ou archive incomplète.

### Réservations effectives et coordination des dépendances

Un chat ouvert, son titre, un état SGS ou une pause ne prouvent pas à eux seuls
une réservation de tout un lot. Vérifier le projet et l’identité du propriétaire,
le change, l’unité réellement travaillée, les fichiers, ressources et la portée
actuelle des réservations. Un chat inactif peut conserver une réservation
valable ; l’absence de preuve ne rend pas l’écriture libre. En cas d’incertitude,
faire clarifier la seule frontière concernée et poursuivre les autres unités.
Des unités disjointes d’un même change peuvent être réparties après vérification
de leur indépendance et coordination effective des écritures et validations.
Si le protocole réserve exclusivement le change entier, obtenir la libération
ou l’accord autorisé par ce protocole ; ne jamais réduire soi-même ce verrou.

Avant sélection, examiner les prérequis réalisables comme candidats débloquants.
Après sélection, traiter les prérequis internes autorisés ; pour un prérequis
hors change, identifier son propriétaire, ses critères et preuves attendues,
puis coordonner ou proposer une extension ciblée. Ne pas changer silencieusement
la cible d’une invocation limitée à un change ni créer un doublon de dépendance.

Appliquer le [contrat commun](SESSION_COORDINATION.md) pour la déclaration,
la publication, la consultation et l’acquittement des avis aux frontières
actives, avec le protocole technique disponible. Le choix pause/arrêt conserve
les conditions propres au présent mandat.

## 3. JOB 1 — SPCM : sélection et préparation

La décision de ce sous-job porte sur la prochaine unité réalisable du change,
pas sur la possibilité de terminer tout le change. Dès que cette unité est
établie, appliquer la sélection autonome du cycle, puis entrer en réalisation.
Ne pas prolonger l’inventaire pour chercher un change entièrement archivable.

Appliquer d’abord l’admissibilité commune. Respecter la cible explicitement
imposée ; sinon, sélectionner de manière argumentée un seul change admissible
existant dans le périmètre déjà autorisé, même si plusieurs sont admissibles.
Cette sélection autonome appartient au cycle CISM ; elle ne modifie pas les
validations requises lors d’une invocation indépendante d’ISM.

Établir en lecture seule l’état des cadrages, de `openspec/config.yaml`, des spécifications actives et des changes. Distinguer les faits observés, les déductions et les informations manquantes.

* Pour une interruption sans clôture avec une cible déjà adoptée ou une demande visant explicitement un change, conserver la cible et appliquer ses règles de reprise et de clôture différée. Sans cible adoptée, reprendre la recherche commune.
* Pour une nouvelle invocation générale après clôture pour dépendances manquantes, examiner les changes existants et sélectionner de manière argumentée un change cohérent actuellement réalisable dans le périmètre autorisé, sans priorité obligatoire pour l'ancienne cible.
* Si un unique change actif admissible existe, ou si un change admissible existant est ainsi sélectionné, passer à `IMPLÉMENTATION` pour cette seule cible sans la modifier pendant ce sous-job.
* La seule présence de plusieurs changes ouverts, dont certains attendent des dépendances, ne déclenche pas `REPRISE`. Si les artefacts du change ciblé sont incomplets ou incohérents et empêchent son implémentation conforme, passer à `REPRISE`. Un change cohérent dont des tâches attendent une dépendance manquante relève de la clôture différée : réaliser les unités indépendantes autorisées puis demander au développeur le choix entre pause et arrêt, sans déclencher `RSM` pour ce seul motif.
* Si aucun change actif admissible n’existe, sélectionner un unique candidat répondant à un besoin résiduel indépendant démontré, fondé sur les spécifications validées, ses dépendances observées et les fondations documentées. Ne pas inventer de priorité, d’exigence, de dépendance ou d’état d’implémentation.

Réutiliser les artefacts d'un change existant sélectionné sans les recréer.
Les créations ci-dessous concernent seulement un candidat nouveau lorsque le
prompt les autorise ; un change en attente ne justifie ni doublon ni nouvelle
création pour contourner ses dépendances.

Pour le candidat retenu, établir le périmètre minimal : objectif, identifiant, artefacts OpenSpec, critères d’acceptation, validations, limites et condition de passage à l’implémentation. Créer uniquement les artefacts OpenSpec nécessaires, puis vérifier UTF-8, LF, syntaxe, validations OpenSpec et absence d’écriture hors périmètre. Lorsque ces preuves sont complètes, passer à `IMPLÉMENTATION`.

Si aucun candidat ne peut être établi, vérifier en lecture seule qu’il n’existe aucun change actif et qu’aucune exigence validée restante ne manque de preuve d’implémentation. Si cette preuve globale est complète, passer à `TERMINÉ` ; sinon passer à `BLOQUÉ` et signaler ce qui empêche la conclusion.

## Cycle par lot de tâches liées ou par tâche isolée

Ce cycle s'applique à toute implémentation autorisée, y compris à sa reprise.
Il ne déclenche aucun codage dans un sous-job limité à l'analyse, à la
préparation, aux spécifications ou à la revalidation sans correction.

Avant de réaliser une unité, identifier ses tâches, les fichiers concernés,
les critères d'acceptation et les contrôles qui permettront de les prouver.
Regrouper systématiquement les tâches qui vont ensemble dans un lot cohérent,
y compris lorsqu'elles sont testables séparément, dès lors que leurs liens et
leurs critères permettent une validation commune utile. Identifier ces liens,
les dépendances et les critères de chaque tâche avant la réalisation. Ce
regroupement facilite les tests et économise des tokens sans différer les
contrôles du lot à la fin du change. Traiter seule une tâche sans lien utile
avec les autres. Ne pas inclure une opération bloquée dans une unité locale réalisable ;
une partie utile de la tâche peut avancer selon la portée opérationnelle
des dépendances, sans valider les critères restants.

Pour chaque unité, respecter l'ordre suivant :

1. Réaliser la modification minimale, avec les tests et la documentation
   nécessaires dans le périmètre validé.
2. Examiner les fichiers réellement touchés et exécuter les contrôles
   applicables : syntaxe, tests ciblés, intégration concernée, contrôles de
   style ou de types configurés, conformité OpenSpec et documentaire,
   UTF-8/LF, absence de secret et d'écriture hors périmètre.
3. En cas d'échec, diagnostiquer, corriger dans le périmètre autorisé puis
   réexécuter les contrôles affectés, jusqu'à satisfaction des critères.
   Ne pas affaiblir un test pour obtenir un succès ; appliquer les règles
   d'arrêt du prompt si la correction exige une décision ou sort du périmètre.
4. Valider l'unité sur les résultats réellement observés, puis seulement
   cocher les tâches dont les critères exacts sont prouvés, lorsqu'elles
   existent, avant de commencer l'unité suivante.

Une unité incomplète ou dont un contrôle requis échoue, est indisponible ou
n'a pas été exécuté reste non validée ; signaler le blocage et conserver la
première étape non prouvée pour la reprise. Si une dépendance manquante empêche
ce contrôle, appliquer la clôture différée ci-dessous et poursuivre les unités
indépendantes autorisées. Une tâche limitée à produire un
fichier ou à écrire des tests se juge sur ce livrable exact ; sa coche ne
prouve ni l'exécution des tests ni la qualification de la fonctionnalité.

Après toutes les unités de réalisation, effectuer une validation globale
finale sur l'état courant du change ou du périmètre de session : interactions, tests
d'intégration et de régression applicables, construction lorsqu'elle est
requise, critères d'acceptation et cohérence du code, des spécifications et
de la documentation. Les succès locaux ne remplacent pas cette validation
avant archivage ou clôture réussie. Il n'est pas nécessaire de rejouer toute
la suite globale après chaque tâche ; les contrôles ciblés restent requis.

Les tâches qui décrivent cette validation globale finale restent ouvertes
jusqu'à son exécution réussie ; elles ne sont pas un prérequis à son lancement.
Elles sont cochées ensuite sur leurs propres preuves, avant l'archivage.

Dès qu'une modification ou une correction, locale ou finale, peut invalider
une preuve précédente, réexaminer cette preuve et remettre en attente les
tâches dont l'achèvement n'est plus prouvé. Réexécuter les contrôles locaux et
globaux affectés, puis valider à nouveau avant de recocher. La validation
finale porte aussi sur les dernières modifications de code, spécifications
et documentation qui affectent ses critères. À la reprise, conserver les
preuves encore valables sans rejouer les effets déjà accomplis. Ne pas
annoncer de succès global tant qu'un contrôle requis reste en échec,
non exécuté ou indisponible.

La fin d'un mandat, toutes les coches locales ou un statut technique READY
ne suffisent pas à autoriser l'archivage ni une clôture réussie. Une clôture
pour blocage ou interruption conserve l'état réel et les contrôles manquants ;
elle ne vaut jamais validation globale réussie.

Ce cycle s'exécute dans l'autonomie déjà accordée, sans nouvelle confirmation
du développeur à chaque tâche. Les autorisations distinctes et les limites
du prompt restent applicables.

### Nouvelle invocation après clôture et choix du change

Distinguer une session interrompue avant sa clôture d'une session effectivement
clôturée pour dépendances manquantes. Réconcilier d'abord les effets, les preuves,
le bilan, le checkpoint lorsqu'il existe et les ressources de la session
précédente. Ne pas sélectionner une autre cible tant qu'un mandat, une permission
ou un effet de l'ancienne session reste non réconcilié.

Une interruption sans clôture reprend le change courant adopté au premier jalon
non prouvé ; sans cible adoptée, elle reprend la sélection commune. Une demande
visant explicitement un change, ou imposant de finaliser
la cible précédente, conserve cette cible : vérifier ses dépendances, réaliser
les unités indépendantes autorisées puis demander le choix entre pause et arrêt
si elle reste bloquée, sans lui substituer silencieusement un autre change.

Après une clôture pour dépendances manquantes, une nouvelle invocation générale
explicitement demandée relance la sélection parmi les changes actuellement
réalisables dans le périmètre autorisé. Un ancien checkpoint, le même chat ou
le même numéro de RUN n'impose pas de reprendre l'ancien change. Une limite à
un seul change borne le travail de cette invocation ; elle ne désigne pas
l'ancienne cible et ne lui donne aucune priorité automatique.

Choisir de manière argumentée, à partir des priorités validées, des exigences
OpenSpec, des fondations documentées, des dépendances satisfaites, des unités
réalisables et de leurs validations, ainsi que des ressources disponibles.
Examiner aussi la capacité d'un candidat à débloquer d'autres travaux, lorsque
les liens de dépendance sont prouvés. Privilégier les changes existants cohérents
et réalisables ; ne choisir ni au hasard ni selon le seul ordre des fichiers.
Expliquer le choix et les motifs d'écartement, dont les dépendances toujours
manquantes de l'ancien change. Si la recherche commune a couvert tout le
périmètre autorisé et que seuls des travaux bloqués subsistent sans candidat
réalisable, produire un bilan puis clôturer, sans attente ni création
destinée à contourner le blocage.

Conserver l'ancien change ouvert, ses tâches, son bilan et les preuves encore
valables ; il redevient candidat dès que ses dépendances permettent un travail
autorisé. Préserver l'historique de l'ancienne cible avant d'actualiser la cible
courante dans les artefacts déjà autorisés. Cette nouvelle sélection n'exige pas
un accord distinct au seul motif que la cible change ; les validations de
périmètre, de préparation ou de création OpenSpec et les autres autorisations
propres au prompt restent applicables. Elle ne relance jamais automatiquement
la session clôturée.

### Rapport durable de blocage et réévaluation

Avant toute clôture pour dépendances insatisfaites et libération des ressources,
enregistrer le bilan dans `openspec/changes/<change>/BLOCKERS.md`, au sein du
change courant laissé ouvert. L'invocation de ce prompt autorise cette création
ou mise à jour documentaire et l'ajout d'un lien relatif vers `BLOCKERS.md`
dans le `tasks.md` existant, dans le seul change déjà autorisé. Référencer aussi
le rapport dans le checkpoint lorsqu'il existe. Cette autorisation ne permet
ni création d'un autre change, ni modification des critères, ni coche sans
preuve ; elle n'autorise pas à créer un `tasks.md` absent. Si aucun change
autorisé n'existe, ne pas en créer pour le seul rapport : conserver le bilan
dans les sorties déjà autorisées et signaler l'absence de dossier de change.

Le rapport contient au minimum :

- l'identifiant du change, le prompt, le RUN et la session lorsqu'ils existent,
  la date UTC du constat et le motif de clôture ;
- les tâches achevées, leurs preuves et les limites de ces preuves ;
- un tableau de toutes les tâches non validées, avec leur identifiant et leur
  libellé exacts, la ou les dépendances bloquantes directes ou indirectes,
  le constat daté et ses preuves, la phase empêchée (réalisation, tests,
  intégration ou validation finale), les contrôles ciblés à effectuer et les
  conditions vérifiables de reprise ;
- les contrôles réussis, échoués, non exécutés ou indisponibles, la prochaine
  étape possible et l'état des ressources à la date du constat, avec la
  référence du checkpoint lorsqu'il existe. Le résultat final de libération
  est ensuite consigné dans ce checkpoint et à l'écran, sans imposer une
  écriture dans le change après libération de sa réservation.

Le bilan conserve les qualifications de nécessité par opération/phase, leurs
justifications et sources datées, les risques et conditions de réexamen, ainsi
que les validations de l'orchestrateur lorsqu'elles sont requises.

Le bilan précise aussi les parties locales réalisées et leurs preuves,
les contrôles différés et les solutions examinées (découpage, contrat validé,
doubles de test et prérequis internes). Justifier pour chaque opération
restante pourquoi elle exige effectivement l'élément manquant ; un état global
du fournisseur ne suffit pas. Ne pas inventer de blocage pour compléter le tableau.

Distinguer une dépendance absente, insatisfaite et non vérifiable ; ne pas
inventer de cause pour une tâche dont le blocage n'est pas établi. Conserver
les constats précédents par entrées datées identifiant leur RUN ou session,
sans les écraser ni dupliquer une même entrée lors d'une reprise. Le rapport
et ses références sont vérifiés par relecture, en UTF-8/LF, avant libération.
La restitution à l'écran indique son chemin. Un échec d'enregistrement est
signalé explicitement avec le bilan disponible et l'état réel des ressources ;
ne pas déclarer le rapport enregistré ni la clôture documentée sans preuve.

À toute nouvelle sélection ou reprise, lire `BLOCKERS.md` lorsqu'il existe
pour chaque change candidat examiné. Revérifier les dépendances sur l'état
courant par des lectures ou contrôles ciblés autorisés sans effet de bord ;
tout contrôle nécessitant une écriture, une réservation, une validation de
périmètre ou un mandat attend ces autorisations. L'absence d'un rapport ancien
ne prouve ni l'absence de blocage ni l'impossibilité de reprendre : reconstituer
les faits accessibles sans écrire dans un change non sélectionné.

Pour chaque candidat, conclure sur preuves actuelles : `TOUJOURS BLOQUÉ`,
`PARTIELLEMENT RÉALISABLE`, `FINALISABLE` ou `ÉTAT NON VÉRIFIABLE`.
Préciser les tâches pouvant maintenant avancer et celles encore empêchées.
`FINALISABLE` signifie que les prérequis permettent de reprendre la finalisation ;
ce statut ne prouve ni validation globale réussie ni autorisation d'archivage.
Après sélection et réservation lorsqu'elle est requise, consigner les nouveaux
constats dans le rapport du change retenu, en préservant son historique.
Ne pas modifier le rapport d'un change actuellement réservé par un autre RUN
ni lancer de surveillance automatique.

### Statistiques dès le blocage et continuité du change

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

### Nettoyage du bilan de blocage après archivage

Pour chaque change achevé, respecter cet ordre : toutes ses tâches, y compris
celles de validation finale, validées sur preuves et cochées ; archivage
OpenSpec réussi et vérifié ; rapport de statistiques produit et vérifié dans
son dossier d'archive ; tentative de maintenance du `STATISTICS.md` global
par le processus CAB, avec état vérifié ; puis suppression du bilan de blocage devenu obsolète.
Utiliser exclusivement le nom `STATISTICS.md`, sans créer de doublon.

L'invocation de ce prompt autorise ce nettoyage dans le seul dossier d'archive
du change traité. Supprimer les fichiers de bilan `BLOCKER.md` et `BLOCKERS.md`
présents dans ce dossier, puis retirer les liens devenus caducs dans son `tasks.md`
existant et actualiser les références courantes du
checkpoint lorsqu'il existe, en conservant la trace historique de résolution.
Ne supprimer aucun autre fichier ni nettoyer d'autres changes ou archives.
Un fichier absent ne nécessite aucune action.

Si une tâche ou un blocage reste non validé, si une preuve requise hors
statistiques globales est incertaine, ou si l’archivage ou le rapport
statistique individuel manque ou échoue, conserver le bilan
de blocage. Vérifier l'absence de ce fichier et des liens caducs après
nettoyage, puis tracer le résultat dans le bilan final. En cas d'échec, reprendre
uniquement le nettoyage restant, sans réarchiver ni déclarer la clôture réussie.
Ce contrôle précède la clôture avec succès ou la sélection du change suivant.

### Dépendances manquantes et clôture différée du change

Avant le constat d'épuisement des unités réalisables, appliquer la qualification
argumentée de chaque besoin restant ; une dépendance différable n'empêche pas
l'opération locale conforme. Une qualification à déterminer exige l'investigation
ciblée ou la décision nécessaire, sans bloquer les autres travaux autorisés.


Valider sur preuves et cocher chaque tâche achevée selon ses critères exacts.
Lorsqu'une dépendance manque, appliquer « Portée opérationnelle des
dépendances » : réaliser les opérations locales utiles sur contrat validé et
poursuivre les autres unités autorisées. Laisser en attente les seuls contrôles
qui exigent la dépendance réelle, sans cocher une tâche dont les critères
restent incomplets. Vérifier contrats, données, ressources et preuves de chaque
opération, au-delà des seuls fichiers distincts. Ne pas contourner la dépendance
ni affaiblir les critères ; toute extension suit les autorisations applicables.
Une tâche de production de sources peut être validée selon ses propres
critères ; sa coche ne prouve pas une intégration ou une qualification encore
impossible.

Cette branche concerne une cible imposée ou adoptée dont les unités autorisées
sont épuisées, ou une absence de candidat établie sur l’ensemble du périmètre
selon la méthode commune. Tant que la sélection reste incomplète, poursuivre
la recherche ; ne pas proposer seulement pause ou arrêt. Présenter d’abord les
solutions concrètes de déblocage et la recommandation lorsqu’un arbitrage peut
rendre une unité réalisable. Un autre candidat identifié après adoption est
proposé comme réorientation, sans substitution silencieuse de cible.

Dans ces seules conditions, demander explicitement au développeur de
choisir entre la mise en pause de la session et l'arrêt habituel pour dépendances
manquantes, avec désarmement du RUN lorsqu'il existe. Présenter les dépendances,
les travaux restants et les effets connus des deux choix. Sans décision explicite,
ne choisir ni la pause ni l'arrêt à sa place ; suspendre les seules opérations
concernées et préserver les protections nécessaires aux effets incertains.
Ne maintenir aucune boucle de surveillance ou de réessai automatique et ne pas
ouvrir un nouveau change pour prolonger l'attente. Le change reste ouvert dans
les deux cas ; aucune réussite globale, livraison ou archivage forcé n'en découle.

Si la pause est choisie, sauvegarder l'état de reprise et les preuves disponibles,
réconcilier les opérations engagées et appliquer la pause sûre selon le protocole
applicable, sans clôturer ni désarmer le RUN. Conserver les protections imposées
par les effets incertains et ne pas perturber les autres sessions. La reprise
reste soumise à une demande explicite et à la vérification des dépendances et des
preuves ; une notification ne lève pas la pause. Si la pause sûre ne peut être
établie, signaler le blocage sans prétendre qu'elle est effective.

Si l'arrêt est choisi, appliquer la clôture pour dépendances manquantes et les
rapports, réconciliations, désarmement et libérations prévus ci-dessous. Une
libération de ressources ne clôt pas le change OpenSpec.

Avant la clôture, enregistrer le bilan dans `BLOCKERS.md` selon la section
« Rapport durable de blocage et réévaluation », puis laisser CAB créer ou amender
`STATISTICS.md` selon « Statistiques dès le blocage et continuité du change » ;
vérifier les deux rapports et les références depuis `tasks.md` et le
checkpoint lorsqu'ils existent.
Pour chaque tâche non validée, préciser toutes les dépendances bloquantes,
leurs preuves, la phase empêchée et les conditions vérifiables de reprise.
Les contrôles empêchés restent explicitement non exécutés ou indisponibles ;
ils ne sont ni cochés ni exigés comme réussis pour cet arrêt partiel.

Si l'arrêt a été choisi, libérer les ressources propres à la session après sauvegarde et
réconciliation de l'état réel, sans supprimer les travaux ni les preuves,
sans interrompre les ressources d'autres sessions et sans masquer un effet
inconnu. Si une libération échoue, signaler la ressource encore détenue et
la cause ; ne pas la déclarer libérée. La reprise est ultérieure et
explicitement demandée : vérifier alors les dépendances, la propriété des
ressources et la validité des preuves affectées avant de poursuivre.

## 4. JOB 2 — ISM : implémentation et archivage

Inventorier en lecture seule le seul change sélectionné et ses artefacts avant toute écriture ; les autres changes ouverts restent hors périmètre. Implémenter uniquement ses tâches non prouvées, par la modification minimale conforme aux spécifications, cadrages et comportements à préserver.

Appliquer le cycle par lot de tâches liées ou par tâche isolée ci-dessus : réalisation, tests ciblés, corrections, nouveaux contrôles, validation sur preuves puis coche avant l’unité suivante.

Réaliser ces unités même si l’intégration ou la validation finale du change est
indisponible. Dans ce cas, conserver leurs preuves et les tâches globales
ouvertes, puis appliquer la clôture différée seulement après réalisation des
unités autorisées. L’archivage ci-dessous est conditionnel ; son impossibilité
prévisible ne suspend pas l’entrée ni la progression dans ce sous-job.

Lorsque toutes les unités de réalisation sont validées, exécuter la validation globale finale et corriger puis revalider les écarts dans le périmètre autorisé. Archiver le change seulement après réussite des validations locales et globale finale et preuve de tous les critères, puis vérifier l’archivage et le rapport de statistiques. Effectuer et vérifier ensuite le nettoyage conditionnel du bilan de blocage selon la section dédiée. Appliquer ensuite « Git sur demande explicite », sans opération Git automatique, et rapporter le résultat ou l’absence de demande avant de passer à `SÉLECTION` et de reprendre le JOB 1, sans créer de conversation enfant.

Si une contradiction ou une absence dans les spécifications ou les cadrages empêche une implémentation conforme, ne pas modifier le code pour la contourner et passer à `REPRISE`. Si une erreur ou une validation en échec ne peut pas être résolue dans le périmètre autorisé, passer à `BLOQUÉ` avec les preuves observées.

## 5. JOB 3 — RSM : reprise conditionnelle des spécifications

Ce sous-job n’est exécuté que pour une incohérence observée dans OpenSpec ou les cadrages, jamais après chaque archivage. Établir d’abord, en lecture seule, l’inventaire exact des éléments incohérents, de leurs dépendances, des artefacts manquants, des corrections minimales possibles et de leur impact sur le change actif.

Présenter ensuite au développeur la reprise proposée : fichiers OpenSpec et de cadrage concernés, objectif, critères, validations, risques, exclusions et condition de retour au cycle. Attendre sa validation explicite avant toute écriture de reprise.

Après cette validation, corriger uniquement les artefacts autorisés, valider leur cohérence et leurs validations OpenSpec, sans implémenter de code dans ce sous-job. Si la reprise réussit, revenir à `SÉLECTION` afin de recalculer l’état réel. Si elle révèle une nouvelle exigence fonctionnelle, un besoin de code non spécifié, une contradiction insoluble ou une erreur, passer à `BLOQUÉ`.

## 6. Terminaison et restitution

La couverture terminale porte sur le périmètre autorisé du cycle. Un objectif
global exige les preuves pour l’ensemble du projet ; une couverture partielle
ne vaut jamais achèvement global. Les changes hors périmètre restent préservés.


La session ne passe à `TERMINÉ` qu’après preuve que toutes les exigences OpenSpec validées ont été couvertes par des changes archivés ou qu’elles ne nécessitent aucune implémentation, sans change actif ni incohérence restante.

Pour des dépendances manquantes, demander le choix explicite entre pause et
arrêt selon « Dépendances manquantes et clôture différée du change ». Si l'arrêt
est choisi, enregistrer et vérifier le bilan de blocage et ses références,
traiter le delta documentaire avant libération, puis passer à `BLOQUÉ` et
libérer les ressources propres à la session. Le change reste ouvert. En cas de
pause, conserver la cible et appliquer les conditions de pause sûre ; aucune
clôture ni sélection d'un autre change ne découle de ce choix.

À `BLOQUÉ`, après sauvegarde du bilan et libération réconciliée des ressources,
ne réaliser aucune écriture supplémentaire et restituer : l’état courant, les faits observés, le change concerné, les fichiers modifiés, les validations exécutées et leurs résultats, l’écart ou l’erreur, l’impact et la décision requise du développeur.

À `TERMINÉ`, restituer les changes préparés et archivés durant la session, les fichiers modifiés, les validations réellement exécutées, les critères prouvés, les écarts éventuels et la preuve qu’aucun travail OpenSpec implémentable ne reste.

## 7. Matrice de cohérence

Pendant chaque itération et avant la terminaison, vérifier dans le seul périmètre concerné la cohérence entre le projet réel, `AGENTS.md`, `PROJECT.md`, `TECHNICAL.md`, `BUILD.md`, `DEVELOPMENT_MAP.md`, `README.md` et `openspec/specs/`. Signaler toute divergence hors périmètre sans la corriger.

---
Version : <VERSION>
