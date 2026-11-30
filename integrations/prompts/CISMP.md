# orchestrated-iterative-specifications-cycle-model

Version : 1.0.22

## CAB obligatoire et coordination autonome

Appliquer [SESSION_COORDINATION.md](SESSION_COORDINATION.md), version 1.6,
résolue depuis le dossier et l’index de DEVOPS.md. CAB distribué est obligatoire
pour cette session sur tout projet ; aucun protocole alternatif n’est implicite.
Charger le contrat actif, vérifier ses capacités et obtenir le rattachement réel
projet/session/RUN avant codage. Une lecture du contrat ne prouve pas l’activation.
Le mode est piloté sous mandat autonome CAB : les choix nécessaires sont tranchés
avant codage, puis le codeur réalise, teste, corrige et coordonne seul dans son
périmètre. Le parent traite les exceptions et la revue finale, sans validation
par outil, fichier ou résultat intermédiaire.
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

Résoudre `CISM.md` depuis le dossier et l’index indiqués dans `DEVOPS.md`,
puis le lire intégralement avant le premier mandat métier. CISM est la source
du contrat métier commun, y compris ses conditions d’entrée, autorisations,
paramètres métier, livrables, validations, maintenance documentaire
applicable et critères de réussite. Ses références méthodologiques conservent
leur portée et ne lancent aucun autre workflow.

CISMP adapte uniquement les acteurs, mandats, réservations, preuves techniques,
état de reprise, paramètres techniques de session et clôture technique selon
`PROTOCOLE_PILOTAGE`. Ces adaptations ne créent aucune autorisation métier.
Les rappels ci-dessous ne constituent pas un contrat métier distinct. Une
divergence avec CISM est signalée avant l’action concernée ; elle n’est pas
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

Avant tout pilotage, charger le contrat CAB distribué actif et les références
nécessaires au mandat autonome. `PROTOCOLE_PILOTAGE` désigne obligatoirement
ce contrat CAB pour ce prompt, sans nom de fichier local imposé. AGENTS.md
fournit le contexte et les protections du projet, sans choix d’un autre protocole.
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
5. `DEVOPS.md` ;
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

Appliquer la [condition d’entrée par unité](CISM.md#condition-dentrée-en-réalisation--une-unité-pas-un-change-archivable)
pour les opérations de réalisation déjà autorisées : une unité locale utile
suffit même si le change ne peut pas être terminé ni archivé dans l’invocation.
Ne pas filtrer les candidats sur leur archivabilité. Vérifier les inconnues
accessibles et résoudre les détails techniques internes dans l’autorité du
parent ; une demande de décision réservée doit citer l’exigence qui la réserve.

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

En pilotage, l'orchestrateur valide la qualification sur les preuves du
codeur avant les mandats concernés ; le codeur ne s'accorde pas seul le report.
Les décisions réservées restent soumises au développeur. Conserver le contrat
de CISM dans les sous-jobs autorisés sans l'étendre aux prompts autonomes.

## Development Map et registre des codes de lot

Dans la racine réelle du projet cible, lire d’abord `DEVELOPMENT_MAP.md`
après `DEVOPS.md` et avant les sources OpenSpec, selon l’ordre ci-dessus.
Examiner ensuite `openspec/BATCH_CODES.md` lors de l’analyse OpenSpec,
lorsqu’il existe et est non vide. Résoudre
le prompt ACL depuis le dossier et l’index indiqués dans `DEVOPS.md` ;
sa seconde partie définit les conventions de cartographie et de progression.
Cette consultation ne lance pas ACL.

### Codes de lot — conformité obligatoire à ACL

Avant toute création ou tout amendement autorisé d’un change, y compris de
ses tâches ou rapports, lire la première partie d’`ACL.md`, résolue depuis
le dossier et l’index des prompts indiqués dans `DEVOPS.md`, et respecter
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
la troisième partie d’`ACL.md`, résolue depuis le dossier et l’index des
prompts indiqués dans `DEVOPS.md`. Appliquer sa convention aux sous-lots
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

## Règles communes de pilotage

Avant toute initialisation, les deux agents chargent les obligations de
`PROTOCOLE_PILOTAGE` applicables au mandat, notamment « Identité, coordination et autorisations
des RUN ». Cette section définit le nommage, la reprise et la vérification des
autorisations durables. Elle conserve les barrières, le périmètre, les
conditions terminales et les validations distinctes du présent prompt.
Un sous-job hérite de l'identité et des accords applicables du RUN parent ;
l'agent de codage ne s'accorde aucune autorisation supplémentaire.

## Invocation et feu vert conditionnel

L'invocation explicite de CISMP pour lancer un RUN vaut feu vert conditionnel
après réussite des préconditions de `PROTOCOLE_PILOTAGE`. Ne pas redemander
cet accord lorsqu'il est prouvé, applicable et non révoqué. Une citation, une
analyse ou une modification du prompt ne lance aucune session.
Les validations distinctes du cycle, notamment une reprise RSMP, restent
requises ; ce feu vert n'étend pas le périmètre fonctionnel autorisé.

## Autorisation des tests PostgreSQL

Les tests PostgreSQL sont totalement autorisés. Les valeurs d'accès de la
base PostgreSQL sont indiquées dans `DEVOPS.md`.

Cette autorisation couvre le chargement des variables d'accès nécessaires par
le seul processus qui réalise les tests, sans nouvelle validation du
développeur. L'orchestrateur transmet cette autorisation à l'agent de codage.
Les valeurs secrètes restent dans le processus de test : ne jamais les lire
avec un outil d'agent, les transmettre au modèle, les afficher, les journaliser
ou les copier dans un prompt, un état de reprise, un rapport ou les sources.
Les mandats unitaires et les permissions techniques applicables restent
requis pour les opérations qui y sont soumises.

## Propositions et corrections ciblées

Découper les propositions en petites unités cohérentes, puis utiliser des
corrections ciblées. **La longueur n’est pas un critère de qualité**.

## Lecture intégrale du prompt

Lorsqu’un sigle de prompt est demandé, CGPT MUST lire intégralement `PROMPTS/INDEX.md`, résoudre le fichier associé, puis lire ce fichier intégralement avant toute analyse, synthèse, délégation ou action. Le contenu intégral du fichier résolu prévaut sur toute synthèse ou interprétation antérieure.

## Préférence d’environnement d’exécution

DE TOUJOURS TRAVAILLER HORS SANDBOX lorsque la plateforme l’autorise. Cette préférence ne remplace pas les autorisations, le sandbox ou les contrôles de sécurité imposés par l’environnement d’exécution.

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

<SESSION NAME> = à définir par l’agent orchestrateur
<VERSION> = 0.15
<AGENT ORCHESTRATEUR> = agent qui reçoit la demande du développeur
<AGENT CODAGE> = résolu selon PROTOCOLE_PILOTAGE
<ENVIRONNEMENT AGENT CODAGE> = à vérifier dans l’environnement réel

---

## État de reprise et surveillance du RUN

L'invocation autorise l'orchestrateur à créer, lire et actualiser exclusivement
`output/cismp/<run_id>/state.json`, non versionné. Cette exception autorise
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

### Autorisation explicite des tests avec navigateur externe

Dans le seul périmètre de tests prévu par ce prompt et validé par le
développeur, son invocation après le feu vert vaut autorisation explicite
d’utiliser un navigateur externe aux outils CUA, notamment Chromium déjà
installé, en mode headless ou avec interface. Cette autorisation couvre
explicitement un autre moyen de pilotage que CUA, tel que CDP ou un script
d’automatisation utilisant les outils déjà disponibles. L’orchestrateur ne
redemande pas cet accord pour chaque test ou pour ce seul choix de technologie,
y compris lorsque CUA ne dispose d’aucun navigateur utilisable.

Employer un profil vierge et éphémère dans la racine autorisée du projet,
sans profil personnel, compte connecté ni secret. Conserver les protections
du navigateur et limiter les accès au projet et à l’environnement de test
autorisé. Borner l’exécution, arrêter les seuls processus de test créés,
nettoyer leurs artefacts temporaires et rapporter les preuves réellement
observées. Chaque opération nécessitant une permission native conserve son
mandat unitaire, sa décision explicite corrélée et son exécution unique.

Cette autorisation ne couvre aucune installation, nouvelle dépendance,
désactivation de protection, extension de périmètre, connexion à un compte,
transmission de données sensibles ni accès externe non déjà autorisé.
Les confirmations spécifiques imposées par la plateforme restent applicables.

Résoudre le projet et sa racine à partir de l’environnement réellement observé
et des cadrages autorisés, puis employer les chemins déclarés dans
`DEVOPS.md`. Les valeurs du modèle ne constituent pas une preuve de
l’existence d’un conteneur. Toute instruction d’arrêt de conteneur ci-dessous
s’applique seulement à un conteneur effectivement utilisé pour ce RUN et dont
l’arrêt est explicitement autorisé ; sinon, la déclarer non applicable sans
arrêter l’agent de codage. Les paramètres de ce prompt priment sur les valeurs par
défaut d’un autre modèle consulté.

L’autorisation des tests PostgreSQL et du chargement de leurs variables par
le seul processus de test est définie dans la section « Autorisation des tests
PostgreSQL ». L’agent ne lit pas `project.env` et ne reçoit aucune valeur
secrète.

## Outils déclarés et remédiation d’environnement

Résoudre les exécutables et l'environnement réel depuis `DEVOPS.md` et
employer les chemins déclarés. Une indisponibilité doit être diagnostiquée
sur preuves ; réconcilier tout effet avant un nouveau mandat. Les procédures
de récupération et les permissions restent celles de `PROTOCOLE_PILOTAGE`.

Les inspections Git autorisées passent exclusivement par CAB.

Toujours s’exprimer en français. Respecter `AGENTS.md`, les cadrages et les sources OpenSpec applicables. Avant toute invocation d’OpenSpec, lire `DEVOPS.md` et employer le chemin explicite prévu pour l’environnement réel de l’agent de codage. Les sources exclues par `AGENTS.md`, notamment secrets, fichiers `.env`, configurations locales et répertoires générés, ne sont jamais lus ou exposés.

Les commandes Bash, système, Docker et OpenSpec sont exécutées une par une, avec un appel distinct, sans `&&`, `;`, `||` ni regroupement de commandes. Chaque résultat est examiné avant la commande suivante.

## Prompt de cadrage de l'agent de codage

Avant tout premier mandat métier d'une session codeur, l'orchestrateur doit
réaliser et vérifier le cadrage suivant, après les préconditions applicables
à cet amorçage dans `PROTOCOLE_PILOTAGE` :

1. Résoudre le dossier et l'index des prompts depuis `DEVOPS.md` du projet
   réel ; identifier `ACSP` dans cet index et lire intégralement la source
   courante. Relever chemin résolu, version déclarée, SHA-256 et longueur
   source. Ne pas supposer une fourniture préalable par le développeur, ni
   imposer un chemin de repli ou une copie embarquée. Après régénération de
   `DEVOPS.md`, relire les informations nécessaires à cette résolution.
2. Transmettre le contenu intégral d'ACSP à la session codeur exacte par le
   mécanisme autorisé du protocole. Un résumé, un lien ou un chemin seul ne
   remplace pas cette transmission. Si plusieurs parties sont nécessaires,
   vérifier ordre et complétude de l'ensemble sans troncature silencieuse.
3. Vérifier les traces natives accessibles de transmission complète et de
   lecture/chargement, corrélées au projet, change, RUN et session lorsqu'ils
   existent, ainsi qu'au chemin, à la version, à l'empreinte et à la longueur
   source. Obtenir l'accusé du codeur identifiant le cadrage reçu et les
   obligations applicables. Une affirmation textuelle, un accusé seul ou une
   empreinte recopiée ne prouve pas le chargement ; l'empreinte identifie la
   source sans prouver sa compréhension. Ne pas inventer un reçu manquant.
4. Consigner ces références et le résultat dans la conversation ou le
   checkpoint déjà autorisé. Ne confier le premier mandat métier qu'après
   preuve concordante du chargement intégral et satisfaction des autres
   autorisations. Le cadrage ou sa lecture d'amorçage n'autorise ni codage
   ni accès métier supplémentaire. Si résolution, transmission ou preuve est
   impossible ou incertaine, suspendre les seuls mandats métier de cette
   session, signaler la limite et poursuivre les travaux indépendants autorisés.

Répéter ce cadrage pour chaque nouvelle session native de codeur, même dans
le même RUN ou pour un change suivant ; ne pas réutiliser le reçu d'un autre
codeur. À la reprise ou après compactage, vérifier session, source, preuve et
présence des règles dans le contexte. Recharger et revérifier si le contenu
ou la version a changé, si le contexte est perdu ou si la preuve est incertaine.
Une preuve encore valable pour la même session et source peut être conservée
après vérification, sans retransmission répétitive inutile.

Référencer le cadrage actif dans les mandats et contrôler son application
dans les comptes rendus. Un écart suspend les opérations concernées jusqu'à
correction et revalidation dans les autorisations applicables, sans rejouer
un effet incertain. ACSP complète `AGENTS.md`, le présent prompt et les décisions
de l'orchestrateur ; il ne change pas leur priorité et n'étend pas les droits.
Transport, permissions et mécanismes de preuve restent ceux du protocole
résolu via `AGENTS.md`, sans commande ou API technique ajoutée ici.

# JOB — Cycle itératif piloté des spécifications OpenSpec : <SESSION NAME>




## 1. Préconditions et délégation

Vérifier le feu vert conditionnel de l'invocation et les préconditions de
`PROTOCOLE_PILOTAGE` avant tout sous-job métier. Réutiliser les accords
applicables et non révoqués sans les redemander ; demander uniquement les
paramètres indispensables manquants.

L'autonomie opérationnelle couvre les sous-jobs normaux du cycle dans les
spécifications validées. Elle ne couvre aucune extension fonctionnelle,
opération Git ou effet externe hors des étapes Git explicitement autorisées,
ni intervention d'infrastructure hors autorisations du protocole du projet.
Les secrets suivent uniquement les mécanismes et autorisations de ce protocole.
Chaque opération conserve son mandat exact et ses preuves corrélées.

## 2. États, autonomie et idempotence

Le cycle comprend :

1. `JOB 1 — SPCMP` : sélectionner et préparer un unique prochain change ;
2. `JOB 2 — ISMP` : réaliser les unités accessibles, valider leurs preuves et autoriser les coches justifiées ; archiver seulement si tous les critères du change sont prouvés ;
3. `JOB 3 — RSMP` : reprendre les spécifications uniquement lorsqu’une incohérence OpenSpec ou documentaire l’exige.

L’orchestrateur conserve et réconcilie un état `SÉLECTION`, `IMPLÉMENTATION`, `REPRISE`, `TERMINÉ` ou `BLOQUÉ`. Avant chaque sous-job, après chaque mandat et après toute interruption, il relit l’état réel OpenSpec, le pilotage et les seuls fichiers concernés.

Les sous-jobs normaux s’enchaînent de manière autonome tant que le seul change réservé du RUN est concerné, que les spécifications sont cohérentes, que les validations réussissent et qu’aucune sortie de périmètre n’est observée. Les règles suivantes sont absolues :

* un seul change réservé est traité à la fois par RUN ;
* appliquer l’admissibilité de CISM avant de réserver ; réutiliser un change admissible avant toute création limitée à un besoin résiduel indépendant démontré, puis réserver atomiquement le lot et son intention sans doublon ;
* aucune tâche n’est cochée sans preuve ;
* aucun change n’est archivé sans toutes les preuves requises ;
* une relance réconcilie l'historique sans dupliquer change, tâche ou archivage ; une interruption sans clôture reprend le premier état non prouvé de la cible courante, tandis qu'une nouvelle invocation générale après clôture pour dépendances manquantes revient à `SÉLECTION` ;
* un test métier en échec suspend le passage à l’unité suivante ou l’archivage et entraîne d’abord une correction puis une revalidation dans le périmètre autorisé, sous mandats unitaires ; les incidents de session suivent la récupération obligatoire ; toute incohérence, mandat refusé, permission non corrélée, risque, dépendance inconnue ou effet externe suspend l’opération concernée ; seule une incohérence OpenSpec ou documentaire peut orienter vers `REPRISE`.

Après chaque résultat, l’orchestrateur décide et mandate immédiatement la
suite utile du change. Il ne termine pas son tour sur « je poursuis » ou
« prochaine étape » si aucune action n’est engagée et qu’aucun obstacle motivé
n’exige le développeur. La dernière unité proposée par le codeur ne borne pas
le reste du change ; vérifier les tâches et parties utiles restantes.

### Changement de cible dans le cycle

Chaque passage à un nouveau change conserve le RUN parent, son historique
et les preuves encore valides. Réconcilier le lot précédent avant la bascule ;
appliquer les règles d'identité, de réservation et de session définies par
`PROTOCOLE_PILOTAGE`. Ne pas transférer une permission consommée ou
inventer une livraison pour libérer un lot.

### Application pilotée des unités développables et de la coordination

Appliquer les sections « Unités développables et autonomie dans le change »
et « Réservations effectives et coordination des dépendances » de CISM avant
réservation. Avant une question sur un profil technique, il vérifie que les
investigations autorisées ont été faites et que le choix dépasse réellement
son autonomie ; demander « examiner le profil recommandé ? » ne remplace pas
cet examen. L’orchestrateur compare les fiches d’unités et privilégie une
réalisation utile et validable ; il ne réserve pas un change pour son seul
audit lorsqu’une unité développable admissible existe. Il décide des détails
techniques compatibles dans le change validé et confie au codeur les mandats
nécessaires, avec les libertés prévues par le protocole ; il valide les preuves
et les coches. Les décisions métier et extensions reviennent au développeur.

Vérifier les réservations et travaux réels plutôt que les titres des chats.
Une répartition d’unités indépendantes ne contourne jamais une réservation
exclusive du change ni les accès et permissions natifs. Les déclarations,
publications, consultations et acquittements de dépendances suivent le contrat
CAB installé, seulement si ses capacités sont disponibles et autorisées.
L’orchestrateur réévalue les avis aux frontières de travail actives et valide
les preuves avant de poursuivre ; il ne réveille pas une pause, ne rejoue aucun
effet et n’interprète pas un avis comme une approbation. Une indisponibilité de
la boîte suspend sa seule utilisation, pas les travaux indépendants autorisés.
Les prérequis hors change restent coordonnés ou soumis à une extension ciblée,
sans bascule implicite d’une invocation limitée à un change.

## 3. JOB 1 — SPCMP : sélection et préparation

La sélection est progressive : un inventaire léger, puis les seules lectures
nécessaires à la première unité admissible compatible avec les priorités
impératives. Dès qu’elle est établie, terminer la sélection et passer au mandat
de réalisation ; ne pas faire produire 115 fiches ou un inventaire détaillé pour
optimiser le classement. Conserver un bilan compact et réutiliser les preuves.
L’examen complet n’est requis que pour soutenir une absence totale de candidat.

L’orchestrateur applique la condition d’entrée par unité de CISM. Il ne demande
pas au codeur « quel change peut être terminé puis archivé ? », mais « quelle
unité utile peut être réalisée et vérifiée maintenant ? ». Un rejet fondé sur
l’archivabilité est renvoyé pour correction avant validation du bilan de
sélection. Dès qu’une unité est établie, sélectionner le change, vérifier la
réservation et le cadrage, puis transmettre le premier mandat de réalisation
avec tâches, fichiers, résultat, contrôles et critères différés. Les gates du
protocole restent obligatoires ; la lecture seule de sélection ne se prolonge
pas au motif que l’intégration finale restera indisponible.

Appliquer la sélection métier de CISM avant toute réservation : respecter
la cible imposée ou choisir de manière argumentée un seul change admissible
existant dans le périmètre du cycle. Les autres candidats et leurs réservations
restent préservés ; les règles d’une invocation indépendante d’ISMP ne sont
pas remplacées par cette autonomie propre au cycle.

L’orchestrateur mandate d’abord l’agent de codage en lecture seule pour inventorier les cadrages, `openspec/config.yaml`, les spécifications actives et les changes. Il distingue les faits, déductions et informations manquantes.

* Lors d'une nouvelle invocation générale après clôture pour dépendances manquantes, réconcilier l'ancien checkpoint et la libération, puis revenir à `SÉLECTION`. Le change historique ne redevient cible que s'il est retenu parmi les candidats actuellement réalisables ; conserver son bilan s'il reste bloqué.
* Appliquer d’abord l’admissibilité de CISM, sélectionner un seul change puis obtenir sa réservation pour ce RUN. Si ce change est prêt à implémenter, passer à `IMPLÉMENTATION`, sans écriture pendant cet inventaire.
* Si le change réservé est cohérent mais attend des dépendances manquantes, réaliser seulement ses unités indépendantes autorisées ; lorsqu'aucune ne reste réalisable, demander au développeur le choix entre pause et arrêt selon la section dédiée.
* Une incohérence du change réservé par ce RUN fait passer l’état à `REPRISE`. Les autres changes attribués sont suivis par leurs propriétaires.
* Sans change actif admissible selon CISM, l’orchestrateur sélectionne un unique candidat répondant à un besoin résiduel indépendant démontré, uniquement à partir des spécifications validées, des dépendances observées et des fondations documentées. La réservation ne modifie pas cette condition métier.

Pour ce candidat, il définit l’objectif, l’identifiant, les artefacts, critères, validations, limites et condition de passage à l’implémentation. Il pilote les mandats unitaires nécessaires à la création des seuls artefacts OpenSpec requis, puis vérifie UTF-8, LF, validation OpenSpec et absence d’écriture hors périmètre. En cas de succès, passer à `IMPLÉMENTATION`.

Si les candidats examinés sont indisponibles, l’orchestrateur poursuit la recherche commune dans les autres changes autorisés et leurs prérequis réalisables. Avant de conclure à l’absence de candidat, il établit la couverture de tout l’inventaire autorisé et consulte les réservations et dépendances. Un conflit de réservation ou de ressources suit le protocole de coordination. Si des dépendances de développement manquent et qu'aucune unité indépendante autorisée n'est réalisable, demander au développeur le choix entre pause et arrêt selon la section dédiée ; laisser les changes ouverts. Seules les preuves métier de CISM permettent `TERMINÉ` : absence de change actif et de travail non couvert dans le périmètre du cycle. L’existence d’un autre RUN ne constitue pas en elle-même un critère métier ; ses réservations et effets doivent être réconciliés. L’arrêt d’une infrastructure partagée conserve ses conditions techniques propres. Une incohérence non résolue suit la procédure de reprise.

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

En session pilotée, l'agent de codage réalise les modifications, les tests
et les corrections et fournit les preuves ; l'orchestrateur les examine,
valide explicitement l'unité puis autorise la coche et le passage à la
suivante. Il examine et valide aussi explicitement les preuves de la validation
globale finale avant l'archivage ou la clôture réussie. Un échec de test métier
se corrige et se reteste dans le périmètre autorisé ; il ne justifie pas à lui
seul une récupération de session ni une bascule de modèle. Un lot ne
constitue jamais un mandat groupé : chaque
édition, commande, correction, mise à jour OpenSpec et archivage conserve
son mandat unitaire et sa permission corrélée lorsqu'ils sont requis.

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

En pilotage, le choix appartient à l'orchestrateur ; l'agent de codage conserve
sa cible jusqu'à un nouveau mandat explicite. Tout changement de cible suit
les réservations, la nouvelle session de codage et le nouveau job requis,
sans effacer l'historique du RUN ni réutiliser une permission consommée.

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

En pilotage, l'agent de codage rédige ou actualise le rapport et le lien dans
`tasks.md` sous deux mandats d'édition distincts lorsqu'ils sont tous deux à
modifier. L'orchestrateur valide le contenu et la preuve d'enregistrement,
référence le rapport dans son checkpoint puis vérifie le gate et la libération.
Cette obligation documentaire est distincte des écritures du checkpoint par
l'orchestrateur ; elle ne permet ni mandat groupé ni écriture hors réservation.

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

En pilotage, l'agent de codage réalise chaque suppression et chaque correction
de lien sous un mandat unitaire distinct, avec la permission native
applicable. L'orchestrateur valide les preuves et actualise son checkpoint ;
il vérifie ce nettoyage avant le gate de livraison, le désarmement et la
libération de la réservation. Aucun mandat d'archivage ni de statistiques
n'autorise implicitement ces suppressions.

### Dépendances manquantes et clôture différée du change

Appliquer l’[obligation de réalisation](CISM.md#obligation-de-réalisation-et-justification-dune-interruption)
dans le périmètre du parent : poursuivre toutes les unités accessibles et
vérifier les bancs autorisés avant de conclure à une impossibilité. Une pause
ou un arrêt pour dépendance exige le bilan argumenté prévu, sa revue par
l’orchestrateur en pilotage et le choix explicite du développeur. La seule fin
d’un mandat ou d’une première unité n’autorise pas une restitution terminale.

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
« Rapport durable de blocage et réévaluation », puis appliquer « Statistiques
des sessions pilotées » dans `PROTOCOLE_PILOTAGE` pour le rapport du
change ouvert ; vérifier les deux rapports et les références depuis `tasks.md` et le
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

En session pilotée, l'agent de codage fournit les preuves ; l'orchestrateur
valide explicitement les tâches puis autorise les coches sous les mandats
unitaires applicables. L'agent rapporte le blocage et ne clôt pas seul la
session. Dès qu'aucune unité indépendante autorisée ne reste réalisable,
l'orchestrateur demande le choix explicite du développeur décrit ci-dessus. Cette cause
est distincte d'un incident opérationnel récupérable : ne pas tenter de la
résoudre en recréant une session, en basculant de modèle ou en attendant.

Si l'arrêt est choisi, l'orchestrateur traite le dernier rapport, réconcilie et clôt les mandats et
permissions du seul RUN, sauvegarde son bilan, vérifie le gate `BLOQUÉ`,
clôture le contrat et libère les ressources sans déclarer de livraison,
selon `PROTOCOLE_PILOTAGE`, avec les preuves requises. Le change OpenSpec reste ouvert ; une réservation libérée
ne clôt pas le change. Un sous-job transmet le blocage au parent, qui demande la décision au
développeur et applique la pause ou la clôture du RUN selon son choix. Terminer le suivi technique propre au RUN selon le protocole ; les arrêts et libérations suivent
les règles de `PROTOCOLE_PILOTAGE`. Ne pas fermer l’agent de codage ni arrêter
une infrastructure partagée pour libérer ce seul RUN.

## 4. JOB 2 — ISMP : implémentation et archivage

L’archivage est une issue conditionnelle de ce sous-job, jamais son préalable.
Mandater la réalisation des unités locales utiles même si le reste du change
ne pourra pas être finalisé dans l’invocation. Valider leurs preuves, conserver
les critères globaux non satisfaits et appliquer ensuite le traitement du
blocage résiduel ; ne pas revenir en sélection sans avoir réalisé une unité
retenue au seul motif que l’archivage sera indisponible.

L’orchestrateur mandate l’inventaire en lecture seule de l’unique change réservé par ce RUN avant toute écriture. Il pilote ensuite les seules tâches non prouvées, avec modification minimale, validations applicables, contrôles de syntaxe, tests, UTF-8, LF, conformité OpenSpec, absence de secret et vérification des preuves du protocole.

L’orchestrateur applique le cycle par lot de tâches liées ou par tâche isolée ci-dessus, valide explicitement les preuves locales puis autorise les coches correspondantes avant l’unité suivante. Après toutes les unités de réalisation, il obtient l’exclusion d’intégration et fait exécuter la validation globale finale sur la base courante. Il fait corriger puis revalider les écarts dans le périmètre autorisé ; seulement après réussite et preuve de tous les critères, il mandate l’archivage OpenSpec et vérifie son succès et STATISTICS.md. Il fait réaliser et vérifie ensuite le nettoyage conditionnel du bilan de blocage selon la section dédiée, puis applique « Git sur demande explicite », sans opération Git automatique ; il rapporte le résultat ou l’absence de demande avant de vérifier la publication commune. Après gate, désarmement et libération réconciliés, il revient à `SÉLECTION`, sans créer de conversation enfant pour l’orchestrateur. Le prochain change utilise obligatoirement une nouvelle session de l’agent de codage selon la règle ci-dessus.

Une contradiction ou une absence dans les spécifications ou cadrages qui empêche une implémentation conforme mène à `REPRISE`, sans contournement dans le code. Un échec de test métier entraîne une correction ciblée puis une revalidation dans le périmètre autorisé, sans recréer la session pour ce seul motif. Les erreurs de session et validations interrompues suivent la reprise obligatoire du mandat et de sa session. Un échec non résoluble dans le périmètre autorisé mène à `BLOQUÉ` selon les conditions terminales ci-dessus.

## 5. JOB 3 — RSMP : reprise conditionnelle

`RSMP` n’est jamais exécuté après chaque archivage. Lorsqu’il est requis, l’orchestrateur réalise d’abord un inventaire lecture seule des incohérences, dépendances, artefacts manquants, corrections minimales et impacts.

Il présente au développeur la reprise proposée : périmètre, fichiers OpenSpec et de cadrage, critères, validations, risques, exclusions et condition de retour au cycle. Il attend une validation explicite avant toute écriture de reprise. Cette validation est distincte du feu vert initial.

Après validation, il pilote les mandats unitaires pour corriger uniquement les artefacts autorisés et exécuter leurs validations. `RSMP` n’implémente pas de code. Une reprise réussie ramène à `SÉLECTION` ; une nouvelle exigence, un besoin de code non spécifié ou une contradiction insoluble impose la décision du développeur. Un incident de pilotage déclenche d’abord la récupération prévue par le protocole ; il ne mène à `BLOQUÉ` que selon les conditions terminales ci-dessus.

## 6. Persistance, clôture et restitution

La couverture terminale porte sur le périmètre autorisé du cycle. Un objectif
global exige les preuves pour l’ensemble du projet ; une couverture partielle
ne vaut jamais achèvement global. Les changes hors périmètre restent préservés.


Après établissement du contrat de travail selon le protocole, l’orchestrateur maintient une session persistante par change, applique la bascule obligatoire à chaque nouveau change et poursuit immédiatement la prochaine étape autorisée après chaque preuve observée. Une attente, un rapport intermédiaire, un mandat terminé ou une absence temporaire de sortie ne constituent pas une fin de RUN.

Le cycle atteint `TERMINÉ` seulement lorsqu’aucun change actif ne subsiste et
que toutes les exigences OpenSpec validées ont une preuve d’implémentation par
un change archivé, ou ne nécessitent aucune implémentation. Pour une dépendance
manquante après épuisement des unités indépendantes, demander explicitement au
développeur de choisir la pause ou l'arrêt. Appliquer la branche choisie selon
« Dépendances manquantes et clôture différée du change » ; le change reste
ouvert. Pour un incident opérationnel, appliquer la récupération et les règles
de clôture pertinentes du protocole. Ne déclarer aucune clôture pour la pause.


Avant une restitution finale, vérifier que les mandats sont clôturés, que les fichiers attendus seuls ont été modifiés, que les validations ont leurs résultats et que la cohérence des cadrages a été contrôlée. À `TERMINÉ`, restituer les changes traités et archivés, les fichiers, validations, preuves, écarts éventuels et la preuve qu’aucun travail implémentable ne reste. En cas d’interruption légitime, produire un point de contrôle factuel sans déclarer le cycle terminé.

L’orchestrateur clôture le pilotage selon `PROTOCOLE_PILOTAGE` à l’état `TERMINÉ`, `BLOQUÉ` ou sur instruction explicite du développeur.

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

## 7. Matrice de cohérence

Pendant chaque itération et avant la clôture, l’orchestrateur vérifie dans le seul périmètre concerné la cohérence entre le projet réel, `AGENTS.md`, `PROJECT.md`, `TECHNICAL.md`, `BUILD.md`, `DEVOPS.md`, `DEVELOPMENT_MAP.md`, `README.md` et `openspec/specs/`. Toute divergence hors périmètre est signalée sans correction silencieuse.

---
Version : <VERSION>
