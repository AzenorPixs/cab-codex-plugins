# archived-change-revalidation-model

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

## Contrat métier commun du couple RCAM/RCAMP

RCAM porte le contrat métier commun du couple : objectifs, périmètre,
conditions d’entrée, autorisations, paramètres métier, livrables, validations,
maintenance documentaire applicable et critères de réussite. RCAMP reprend
ce contrat et adapte uniquement son exécution au pilotage. En direct, l’agent
réalise lui-même le travail autorisé ; aucune délégation de pilotage n’est implicite.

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

## Lecture intégrale et portée du prompt

Lorsqu’un sigle de prompt est demandé, lire intégralement `PROMPTS/INDEX.md`,
résoudre le fichier associé, puis lire ce fichier intégralement avant toute
analyse ou action. Une citation, une analyse ou une modification de ce prompt
ne lance aucune session.

Ce modèle est dérivé de `CISM`. Il remplace son cycle de sélection,
d’implémentation et d’archivage par la revalidation d’un seul change déjà
archivé. Ne pas lancer `CISM`, `SPCM`, `ISM` ou `RSM` comme sous-job.

Lorsqu’il est invoqué directement, l’agent réalise lui-même les opérations
autorisées. Ne démarrer ni OpenCode, ni CAB, ni sondes de pilotage. La présence
du protocole de pilotage désigné par `AGENTS.md` ne transforme pas cette session en pilotage.
`RCAMP` réutilise les sections 1 à 8 ci-dessous avec ses propres règles de
pilotage, de persistance et de clôture.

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

<SESSION NAME> = RCAM<N> - revalidation de <CHANGE ARCHIVÉ>
<CHANGE ARCHIVÉ> = à demander au développeur si absent de l’invocation
<RUN ID> = identité propre à cette revalidation, conservée à la reprise
<DOSSIER SORTIE> = output/rcam/<run_id>/
<VERSION> = 0.3

---

# JOB — Revalidation intégrale d’un change archivé : <SESSION NAME>

## 1. Identification obligatoire du change

Si le nom n’est pas déjà fourni explicitement, demander :
« Quel change archivé dans `openspec/changes/archive/` faut-il revalider ?
Indiquer de préférence le nom complet du dossier, date comprise. »
Attendre la réponse avant de démarrer les tests, les écritures de livrables
ou le pilotage. Ne jamais choisir automatiquement le dernier change archivé.

Résoudre le nom dans la seule archive OpenSpec du projet réel. Accepter un
nom court uniquement s’il désigne sans ambiguïté un dossier archivé ; en cas
d’absence ou de plusieurs correspondances, présenter les seuls candidats
pertinents et demander le nom exact. Refuser un chemin sortant de cette
archive, y compris par lien symbolique. Ne pas substituer un change actif.
Conserver le chemin résolu comme identité stable de la cible.

L’invocation explicite et l’identification non ambiguë autorisent l’audit, les
tests applicables et les seules écritures définies ci-dessous. Une reprise
conserve ce périmètre sans redemander la même validation. Elle ne permet pas
de changer de cible ou d’engager des corrections.

## 2. Autorisations et limites

Toujours s’exprimer en français. Lire et respecter `AGENTS.md`, puis les
cadrages disponibles dans l’ordre prévu et les sources OpenSpec applicables.
Employer les outils, versions et exécutables déclarés dans les cadrages d’environnement applicables pour
l’environnement réellement observé. Les commandes sont exécutées une par une,
avec un appel distinct, sans `&&`, `;`, `||` ni regroupement de commandes.
Chaque résultat est examiné avant la commande suivante.

Appliquer le noyau du protocole CAB distribué (`protocol-core.md` du
skill CAB) et le mandat CAB. Ouvrir un RUN direct de revalidation avec
`RCAM` dans les prompts du cadrage et le change archivé comme cible.
Utiliser les étapes 1 Initialisation, 7 Vérifications, 8 Revue,
10 Nettoyage et 12 Clôture. Les permissions natives restent applicables.
Préserver les sources exclues, les secrets et les journaux sensibles.

Conserver l’archive en place et ses artefacts identiques, y compris les cases
de `tasks.md`. La seule exception dans l’archive est le fichier de statistiques
résolu selon la section 6, qui peut être amendé ou créé. Ne modifier ni le
code, ni les tests existants, ni leurs snapshots ou références, ni les
spécifications, cadrages, dépendances ou configurations du projet, hors seuls
amendements conditionnels de `DEVELOPMENT_MAP.md` et `openspec/BATCH_CODES.md`
selon la section dédiée, ainsi que les générations statistiques gérées automatiquement par le service CAB, sans écriture du LLM.
Ces amendements documentent les preuves actuelles
sans modifier l’état archivé ni les cases historiques. Ne créer
aucun nouveau change, ne synchroniser aucune spécification et ne désarchiver
ou réarchiver aucun change.

Ne corriger aucun écart et ne créer aucun test avant validation explicite
du périmètre correspondant. Un verdict d’audit ou une proposition de
correction ne vaut pas autorisation d’implémentation. L’état Git ne doit pas
être inspecté sans demande explicite ; aucun commit, push, changement de
branche ou autre mutation Git n’est autorisé.

L’invocation autorise les seuls livrables non versionnés sous
`<DOSSIER SORTIE>` : `state.json`, `REVALIDATION.md` et les preuves de test
nécessaires, sans secret. Les commandes de test et de construction de test
s’exécutent à l’étape 7 dans l’atelier CAB sous /tmp. Toute sortie temporaire
reste dans cet atelier. CAB conserve ses reçus en dehors de l’atelier.

Les tests PostgreSQL sur un environnement de test autorisé sont permis. Le
seul processus de test peut charger les variables d’accès par le mécanisme
déclaré dans les cadrages d’environnement applicables ; aucune valeur secrète ne doit être lue par un outil
d’agent, transmise au modèle, affichée, journalisée ou copiée dans un livrable.
Cette autorisation ne couvre aucune migration ou écriture en exploitation.

Les vérifications navigateur applicables peuvent employer les navigateurs et
outils déjà disponibles, y compris un navigateur externe en mode headless.
Utiliser un profil vierge et éphémère dans l’atelier de test sous /tmp du RUN, conserver les
protections du navigateur et limiter les accès à l’environnement de test.
Ne pas installer de dépendance, utiliser de compte personnel, modifier
l’infrastructure ou étendre les accès externes sans autorisation distincte.

## 3. Inventaire et état initial

Lire les artefacts disponibles du change : proposition, design, tâches,
deltas de spécifications et statistiques existantes. Consulter les
spécifications actuelles et les évolutions ultérieures seulement lorsqu’elles
éclairent une exigence ou une tâche de cette archive. Ne pas parcourir
récursivement tout le dépôt lorsque des recherches ciblées suffisent.

Inventorier toutes les tâches et sous-tâches, cochées ou non, avec leur
identifiant et leur libellé exacts. Conserver séparément leur état historique.
Si `tasks.md` manque ou n’est pas exploitable, ne pas recréer une liste
supposée : rapporter le blocage et demander la décision indispensable.

Avant les tests, relever l’inventaire des chemins et les empreintes des
fichiers autorisés de l’archive et des sources, tests, spécifications et
cadrages concernés, sans Git ni lecture de fichiers exclus. Identifier
séparément le fichier de statistiques autorisé dans l’archive, le global dérivé géré par CAB et les deux documents de maintenance s’ils
sont présents et exploitables. Pour ces derniers, tracer
les seules entrées affectées et les preuves justifiant chaque amendement.
Conserver les références de cet état initial pour le contrôle final ; un fichier
exclu n’est ni lu ni haché.

Définir les critères et tests applicables à chaque tâche. Repérer les
ressources partagées et obtenir un état stable avant de vérifier le code.
Ne pas exécuter cette session directe en concurrence avec un travail piloté
dans le même répertoire. Une modification concurrente invalide les preuves
affectées ; la signaler et revalider après stabilisation, sans l’annuler.

## 4. Revalidation tâche par tâche

Une case `[x]` indique une réalisation passée ; elle ne prouve pas que tout
fonctionne encore aujourd’hui. Ne reprendre aucune réussite historique comme
résultat actuel sans vérification.

Pour chaque tâche et sous-tâche, sans omission :

1. Identifier l’exigence historique, ses critères et les scénarios associés.
2. Examiner le code actuel et relever les fichiers, symboles et lignes utiles.
3. Vérifier la correspondance entre intention, implémentation, cas limites et
   tests existants. Signaler les scénarios sans couverture.
4. Exécuter les tests et contrôles applicables. Un test partagé peut couvrir
   plusieurs tâches ; donner son identifiant de preuve pour chacune, sans
   multiplier artificiellement les exécutions ni leurs statistiques.
5. Attribuer un verdict motivé et les références des preuves observées.

| Verdict | Condition |
|---|---|
| `CONFORME` | Le code et les contrôles applicables observés prouvent les critères actuels. |
| `ÉCART` | Une contradiction, une absence d’implémentation ou un échec fonctionnel est établi. |
| `NON VÉRIFIABLE` | Une preuve nécessaire manque ou un contrôle est indisponible, interrompu ou impossible dans le périmètre autorisé. |
| `NON APPLICABLE` | Une évolution validée et référencée a explicitement remplacé ou retiré l’exigence historique. |

Distinguer les évolutions intentionnelles documentées, les régressions et les
incohérences de spécification. Une différence avec l’archive ne suffit pas à
prouver une régression ; l’absence de preuve de remplacement ne suffit pas à
déclarer une tâche non applicable.

Pour une tâche composite, détailler les sous-résultats. Un écart prouvé reste
visible même si d’autres critères sont non vérifiables ; ne pas déclarer la
tâche conforme avec une preuve obligatoire manquante.

## 5. Tests et gestion des écarts

Exécuter les contrôles configurés et applicables au périmètre : syntaxe,
tests unitaires et d’intégration, lint, types, construction, PostgreSQL et
navigateurs lorsque nécessaires. Utiliser les options de vérification sans
correction automatique. Une construction ou une validation structurelle
OpenSpec réussie ne remplace pas les tests fonctionnels ; ne pas présenter
une vérification des cases cochées comme une revalidation de l’implémentation.

Pour chaque commande, relever l’environnement, l’horodatage avec fuseau,
la commande sans secret, le résultat, le code de retour et les preuves utiles.
Distinguer succès, échec fonctionnel, erreur technique, interruption et
contrôle non exécuté. Ne jamais annoncer une réussite sans résultat observé.

Un test en échec ou un écart fonctionnel n’autorise aucune correction et
n’arrête pas les vérifications indépendantes possibles. Ne pas relancer
indéfiniment un échec reproductible. Un incident technique peut être retenté
si le rejeu est sûr et justifié ; conserver les deux résultats. Si un contrôle
exige une écriture interdite, ne pas l’exécuter et motiver la limite.

Présenter chaque correction proposée avec l’écart, les fichiers concernés,
l’impact, les validations à prévoir et les éventuelles implications OpenSpec.
La proposition reste sans effet tant que le développeur n’a pas validé son
périmètre ; aucune reprise `RSM` ou `RSMP` n’est déclenchée automatiquement.

## 6. Statistiques : amender l’existant, créer seulement en son absence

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

## 7. Rapport de revalidation et reprise

Produire `<DOSSIER SORTIE>/REVALIDATION.md` avec la cible exacte, le RUN,
les dates, l’environnement et les limites de l’audit. Inclure une ligne par
tâche ou sous-tâche avec : identifiant, libellé, case historique, critères,
preuves de code, preuves de tests, verdict et écarts. Ne pas compter les
agrégats de tâches parentes comme des tâches élémentaires supplémentaires.
Vérifier que le total des verdicts correspond au total des tâches examinées.

Ajouter les commandes et leurs résultats, les contrôles non exécutés et leurs
raisons, les évolutions documentées, les propositions de correction à valider,
le chemin du rapport statistique amendé ou créé et le contrôle d’intégrité.
Ne pas inclure de secret ou de longue sortie brute inutile.

Conserver dans `<DOSSIER SORTIE>/state.json` la cible résolue, le RUN, l’état,
les empreintes autorisées, le dernier jalon prouvé, les preuves, le fichier de
statistiques retenu, les amendements déjà constatés et la prochaine action.
Ne jamais écraser l’état d’un autre RUN. À la reprise, réconcilier cet état
avec les fichiers actuels et les instructions applicables, puis reprendre le
premier jalon non prouvé. Ne pas réutiliser une preuve invalidée par une
modification de sa source, de son environnement ou de ses dépendances.

## 8. Terminaison et restitution

Les états sont `IDENTIFICATION`, `INVENTAIRE`, `REVALIDATION`, `BILAN`,
`TERMINÉ` ou `BLOQUÉ`. Une attente de nom ne vaut pas audit commencé.
`TERMINÉ` signifie audit complet du seul change ciblé ; il ne signifie pas
que toutes ses tâches sont conformes ou que le projet est terminé.

La clôture normale exige un verdict justifié pour chaque tâche, les résultats
ou limites motivées des contrôles, le rapport de revalidation et les
statistiques amendées ou créées avec succès. Des verdicts `ÉCART` ou
`NON VÉRIFIABLE` documentés n’empêchent pas la clôture de l’audit.

Valider l’étape 10 Nettoyage sur le reçu de restitution de toutes les
ressources de l’audit avant d’ouvrir l’étape 12. Un essai échoué reste un
constat du bilan. Un effet indéterminé maintient le nettoyage en attente.

Contrôler les empreintes initiales : tous les artefacts d’archive autorisés à
la lecture doivent être identiques, sauf le seul fichier de statistiques
désigné. Vérifier aussi l’absence d’ajout, de suppression ou de renommage
d’artefact dans l’archive hors cette exception ; les sources, tests et
cadrages contrôlés doivent être préservés, hors amendements conditionnels
justifiés de `DEVELOPMENT_MAP.md` et `openspec/BATCH_CODES.md`, ainsi que de
la maintenance autorisée du couple global et de sa transaction selon le contrat statistique CAB.
Restituer séparément l’état du rapport global, y compris son absence ou son échec,
selon la section dédiée ; il ne fait pas partie des artefacts de l’archive. Pour la cartographie
et le registre, examiner les seules différences autorisées, leurs sources et leurs
preuves datées ; toute autre différence reste inattendue. Vérifier les amendements
requis ou motiver l’absence de modification avant la clôture de l’audit.
En cas de différence inattendue, signaler les faits sans annuler le travail
d’autrui ni déclarer l’intégrité prouvée.

À `BLOQUÉ`, conserver les résultats partiels et préciser le premier jalon
restant et la décision nécessaire. Une interruption ne vaut pas réussite :
produire un point de reprise factuel.

Restituer la cible, les totaux par verdict, les principaux écarts, les tests
exécutés, les limites, les chemins des livrables et la preuve de préservation
de l’archive hors statistiques. Arrêter ensuite la session, sans sélectionner
un autre change et sans corriger les écarts. Toute correction ultérieure
nécessite une validation explicite et distincte de son périmètre.

---
Version : <VERSION>
