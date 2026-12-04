# orchestrated-specification-recovery-model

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

## Contrat métier commun du couple RSM/RSMP

Résoudre `RSM` dans le catalogue Actions de CAB,
puis le lire intégralement avant le premier mandat métier. RSM est la source
du contrat métier commun, y compris ses conditions d’entrée, autorisations,
paramètres métier, livrables, validations, maintenance documentaire
applicable et critères de réussite. Ses références méthodologiques conservent
leur portée et ne lancent aucun autre workflow.

RSMP adapte uniquement les acteurs, mandats, réservations, preuves techniques,
état de reprise, paramètres techniques de session et clôture technique selon
`PROTOCOLE_PILOTAGE`. Ces adaptations ne créent aucune autorisation métier.
Les rappels ci-dessous ne constituent pas un contrat métier distinct. Une
divergence avec RSM est signalée avant l’action concernée ; elle n’est pas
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

## Feu vert et validation du périmètre

Avant le premier mandat autonome, vérifier le feu vert explicite du développeur
et les préconditions de `PROTOCOLE_PILOTAGE`. Réutiliser un accord prouvé,
applicable et non révoqué sans le redemander ; sinon, demander ce seul accord.
Le feu vert reste distinct de la validation du périmètre métier. Sans lui,
ne déléguer aucun mandat autonome et n'autoriser aucune écriture.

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

## Règles communes de pilotage

Avant toute initialisation, les deux agents chargent les obligations de
`PROTOCOLE_PILOTAGE` applicables au mandat, notamment « Identité, coordination et autorisations
des RUN ». Cette section définit le nommage, la reprise et la vérification des
autorisations durables. Elle conserve les barrières, le périmètre, les
conditions terminales et les validations distinctes du présent prompt.
Un sous-job hérite de l'identité et des accords applicables du RUN parent ;
l'agent de codage ne s'accorde aucune autorisation supplémentaire.

## Autorisation des tests PostgreSQL

Les tests PostgreSQL ne sont possibles que lorsqu’ils font déjà partie des
vérifications nécessaires et autorisées par le contrat direct et le périmètre
validé. Le pilotage n’ajoute aucun droit de test applicatif ni de correction.
Les valeurs d’accès restent réservées au seul processus de test autorisé.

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

## Préférence d’environnement d’exécution

Pour les travaux hors tests, privilégier les accès autorisés par la plateforme. Pour les essais, le contrat commun impose l’atelier de test sous /tmp. Cette préférence ne remplace pas les autorisations, le sandbox ou les contrôles de sécurité imposés par l’environnement d’exécution.

## Délégation métier à l’orchestrateur


Après le feu vert explicite du développeur, CGPT reçoit délégation pour approuver ou refuser les mandats unitaires strictement nécessaires à l’objectif validé, sans demander une confirmation supplémentaire pour chaque opération.

Cette délégation couvre les décisions techniques de mise en œuvre, de validation, de correction minimale et d’adaptation à l’environnement d’exécution, lorsque ces décisions restent compatibles avec le change OpenSpec, les règles du projet et le périmètre validé.

CGPT reçoit également délégation pour toute opération OpenSpec nécessaire à l’objectif validé : création, modification, synchronisation, validation, mise à jour des tâches et archivage. Ces opérations doivent rester strictement conformes aux spécifications OpenSpec préalablement validées, sans créer ni étendre un change hors périmètre.

En cas d’ambiguïté ou de divergence entre une règle générale et une contrainte propre à l’environnement, CGPT peut retenir l’interprétation la plus sûre, la plus restrictive et effectivement applicable, à condition de la tracer dans le rapport.

Chaque opération reste soumise à un mandat distinct, avec une cible unique, une décision corrélée et des preuves observées. CGPT doit signaler tout écart, échec ou incertitude.

CGPT est autorisé à générer localement des mots de passe aléatoires et éphémères lorsque leur emploi est strictement nécessaire à un test autorisé. Leur valeur ne doit jamais être lue, affichée, journalisée, transmise au modèle, enregistrée dans un fichier, ajoutée aux sources ou réutilisée après le test.

CGPT est également autorisé à générer localement des certificats et clés privées éphémères lorsque leur emploi est strictement nécessaire à un test autorisé. Les clés privées et certificats générés ne doivent jamais être lus, affichés, journalisés, transmis au modèle, enregistrés dans les sources ou réutilisés après le test ; ils doivent être supprimés avec les artefacts de test associés.

Cette délégation n’autorise pas l’extension du périmètre fonctionnel, l’accès aux secrets hors mécanismes sécurisés du protocole, les opérations destructives hors OpenSpec, les changements d’infrastructure, les commits, les push, ni les modifications de configuration hors du périmètre autorisé par le protocole. Ces actions requièrent une validation explicite distincte du développeur.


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
<VERSION> = 0.4
<ARCHIVAGE OPENSPEC> = inclus uniquement pour les changements finalisés et validés
<AGENT ORCHESTRATEUR> = agent qui reçoit la demande du développeur d’exécuter le RSMP
<AGENT CODAGE> = résolu selon PROTOCOLE_PILOTAGE
<ENVIRONNEMENT AGENT CODAGE> = à vérifier dans l’environnement réel

## État de reprise et surveillance du RUN

L'invocation autorise l'orchestrateur à créer, lire et actualiser exclusivement
`output/rsmp/<run_id>/state.json`, non versionné. Cette exception autorise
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

Employer un profil vierge et éphémère dans l’atelier de test sous /tmp du RUN,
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
les cadrages d’environnement applicables. Les valeurs du modèle ne constituent pas une preuve de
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

Résoudre les exécutables et l'environnement réel depuis les cadrages d’environnement applicables et
employer les chemins déclarés. Une indisponibilité doit être diagnostiquée
sur preuves ; réconcilier tout effet avant un nouveau mandat. Les procédures
de récupération et les permissions restent celles de `PROTOCOLE_PILOTAGE`.

L'état Git n'est pas inspecté sans demande explicite, hors opérations Git
précisément autorisées par le présent prompt. Respecter les exclusions de
sources, les archives closes et les limites métier définies par ce prompt.

# JOB — Reprise des spécifications OpenSpec pilotée : <SESSION NAME>

## Prompt de cadrage de l'agent de codage

Le développeur a fourni `PROMPTS/ACSP.md` à l'agent de codage de la session.
Avant de lui confier son premier mandat, l'orchestrateur s'assure qu'il a lu ce
prompt intégralement. `ACSP.md` encadre la session de l'agent de codage et
complète `AGENTS.md` ; il ne remplace pas les règles applicables au présent
prompt ni les décisions de l'orchestrateur.


## Statistiques selon le protocole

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

## 0. Orchestration persistante

Après validation explicite de la sélection OpenSpec proposée après
l’inventaire et des limites d’action autonome proposées avec elle, le
développeur délègue à
l’orchestrateur l’autorité opérationnelle pour piloter l’agent de codage
jusqu’à la fin complète de l’objectif, y compris
l’archivage OpenSpec éligible.

Le RUN orchestrateur reste actif jusqu’à la restitution finale. Il maintient un
état d’orchestration : inventaire, sélection validée, décisions, mandats,
fichiers touchés, validations, état de chaque changement et prochaine action.
Après interruption ou reprise, il rétablit le pilotage selon `PROTOCOLE_PILOTAGE`,
réconcilie cet état avant tout nouveau mandat et ne repart jamais d’une
hypothèse non vérifiée.

L’orchestrateur explore globalement et en lecture seule les sources OpenSpec
autorisées avant de proposer la sélection. Il établit pour chaque changement ou
spécification à faire ou en cours : objectif, état observable, artefacts,
tâches, critères, dépendances, incohérences, risques et prochaine action
minimale. Il distingue les faits, les déductions et les inconnues.

## Rôles et mandats

L’orchestrateur prépare les mandats, contrôle leurs résultats et enchaîne de
manière autonome ceux qui restent dans le périmètre validé. Il sollicite le
développeur uniquement pour une sortie de périmètre, une contradiction
insoluble, un risque non prévu, une décision structurante ou un effet externe.

L’agent de codage réalise exclusivement les mandats reçus. Il commence
par lire les cadrages dans l’ordre défini ci-dessus, avec `DEVELOPMENT_MAP.md`
après les cadrages d’environnement applicables et avant les sources OpenSpec directement pertinentes, puis rapporte
les exigences et limites avant toute écriture. Il agit en français, avec des
réponses courtes, compacte son contexte au moins une fois par heure, regroupe
les corrections d’un même fichier dans un diff cohérent et exécute toute
commande séparément. Il ne modifie ni le périmètre, ni le code, ni Git.

Chaque mandat indique l’objectif, le changement concerné, les fichiers
autorisés, les critères d’acceptation, les validations, les comportements à
préserver, le délai de progression attendu, les conditions d’arrêt et le retour
à un état sûr non destructif. Un seul mandat d’écriture est actif à la fois.

En cas d’interruption ou d’inactivité inhabituelle, l’orchestrateur gèle le
mandat, examine le dernier retour, les fichiers réellement modifiés, le diff,
les validations et l’état de pilotage. Il reprend, corrige ou bloque le mandat dans le
périmètre validé avant toute nouvelle écriture. Toute modification externe non
attribuable à la session impose la même réconciliation.

## Traçabilité des mandats

Associer chaque demande à un mandat borné et aux identifiants natifs définis
par `PROTOCOLE_PILOTAGE`. Conserver périmètre, décision explicite,
effets et preuves corrélées dans l'état autorisé. Une décision ne couvre
qu'une opération et ne peut être réutilisée. Les formats et interfaces sont
exclusivement définis par le protocole du projet.

## Reprise des spécifications

Pour chaque changement OpenSpec sélectionné, l’agent de codage applique
la modification minimale nécessaire, vérifie la cohérence entre proposition,
tâches, spécifications et cadrages, puis exécute les validations applicables.
Il ne crée pas d’évolution OpenSpec de sa propre initiative et n’archive jamais
un changement sans preuves de son éligibilité. Une découverte est qualifiée :
information sans impact, correction indispensable dans le périmètre, ou
évolution nécessitant une décision du développeur.

Si une reprise nécessite une implémentation de code, le mandat s’arrête après
la mise à jour de spécification nécessaire. L’orchestrateur sollicite alors le
développeur pour ouvrir une session de codage distincte ; il ne transforme pas
cette session de spécifications en session d’implémentation.

## Validations et clôture

Après chaque mandat, l’orchestrateur vérifie les fichiers attendus, le diff,
l’absence de secret, UTF-8, LF, les validations OpenSpec et la cohérence des
cadrages. Il conserve pour chaque mandat le périmètre reçu, les fichiers
touchés, les validations et les preuves du protocole correspondantes.

À l’achèvement, il produit une synthèse préparatoire : inventaire, sélection
traitée, fichiers OpenSpec modifiés, validations, archivages, cohérence,
critères d’acceptation, décisions, blocages et travaux restants
observé. Il n’effectue plus d’écriture, sauf mise à jour de son état de reprise,
amendements conditionnels autorisés de la cartographie et du registre selon
la section dédiée, maintenance du `STATISTICS.md` global existant selon
le contrat statistique CAB, archivage éligible déjà validé et rapports requis selon
« Statistiques des sessions pilotées » dans `PROTOCOLE_PILOTAGE`, dans le
change ouvert ou son archive selon le cas. Les amendements restent exécutés
par l’agent de codage sous mandats distincts par fichier, vérifiés par
l’orchestrateur.

Il vérifie qu’aucun mandat n’est actif et que chaque `STATISTICS.md` attendu
est vérifié selon le protocole dans le dossier attendu. Il clôture le pilotage
selon `PROTOCOLE_PILOTAGE`. Si la clôture du pilotage ou l’arrêt du conteneur échoue,
il avertit le développeur et attend sa décision. La restitution finale unique
est émise seulement après cette séquence ; elle référence les rapports produits
ou en attente et ne présente jamais un objectif incomplet comme achevé. En cas d’interruption légitime, il produit un bilan partiel selon RSM,
sans déclarer l’objectif achevé ni reprendre automatiquement.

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

## Matrice de cohérence globale

Pendant l’exploration, puis avant la clôture de la session, établir et mettre à
jour une vision transversale limitée au périmètre concerné :

| Élément | Responsabilité |
| --- | --- |
| Projet réel | État effectivement observé |
| `AGENTS.md` | Règles applicables aux LLM et agents |
| `PROJECT.md` | Cadrage général, fonctionnel et architectural |
| `TECHNICAL.md` | Cadrage technique |
| `BUILD.md` | Construction, packaging et déploiement |
| Cadrages d’environnement applicables | Outils et environnement de développement |
| `DEVELOPMENT_MAP.md` | Cartographie des lots, changes, dépendances et avancements ; synthèse subordonnée aux sources de vérité |
| `README.md` | Présentation synthétique et publique |
| `openspec/specs/` | Exigences et comportements spécifiés |

Rechercher les contradictions, absences, chevauchements et informations placées
dans un document inadapté. L’absence d’un fichier optionnel est constatée sans
être comblée artificiellement. L’objectif n’est pas de répéter chaque
information partout : chaque information doit avoir un emplacement de référence
pertinent ; les autres documents peuvent seulement la synthétiser ou y renvoyer
sans duplication inutile.

Avant toute restitution finale, archivage OpenSpec ou démarrage du mandat
suivant, ajuster de manière minimale les fichiers de cadrage, la documentation
publique ou les spécifications devenus inexacts du fait du travail réalisé. Ces
fichiers et leurs validations doivent être inclus dans le périmètre proposé
avant écriture. Toute divergence découverte hors périmètre est signalée au
développeur ; elle n’est ni masquée ni corrigée silencieusement. La restitution
indique la matrice revue, les fichiers ajustés et les écarts restants.
