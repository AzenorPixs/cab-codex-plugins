# Préparation de la Première Session de Codage pilotée — modèle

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

Version : 0.0.4

## Contrat métier commun du couple PPSC/PPSCP

Résoudre `PPSC` dans le catalogue Actions de CAB,
puis le lire intégralement avant le premier mandat métier. PPSC est la source
du contrat métier commun, y compris ses conditions d’entrée, autorisations,
paramètres métier, livrables, validations, maintenance documentaire
applicable et critères de réussite. Ses références méthodologiques conservent
leur portée et ne lancent aucun autre workflow.

PPSCP adapte uniquement les acteurs, mandats, réservations, preuves techniques,
état de reprise, paramètres techniques de session et clôture technique selon
`PROTOCOLE_PILOTAGE`. Ces adaptations ne créent aucune autorisation métier.
Les rappels ci-dessous ne constituent pas un contrat métier distinct. Une
divergence avec PPSC est signalée avant l’action concernée ; elle n’est pas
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

Résoudre `ACL` dans le catalogue Actions de CAB et appliquer son « Contrat
ACL des prompts qui écrivent dans OpenSpec » au seul périmètre autorisé.
Respecter l’ordre de lecture, la stabilité des codes et des sous-lots,
la primauté des preuves et la maintenance conditionnelle des supports.
Intégrer les contrôles et les amendements nécessaires aux mandats concernés
et à leur revue. L’initialisation, l’attribution de codes et la convergence
globale suivent le rapport et la validation propres à ACL.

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

## État de reprise et surveillance du RUN

L'invocation autorise l'orchestrateur à créer, lire et actualiser exclusivement
`output/ppscp/<run_id>/state.json`, non versionné. Cette exception autorise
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
autorisé. Arrêter les seuls processus de test créés,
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

## Délégation métier à l’orchestrateur


Après le feu vert explicite du développeur, CGPT reçoit délégation pour approuver ou refuser les mandats unitaires strictement nécessaires à l’objectif validé, sans demander une confirmation supplémentaire pour chaque opération.

Cette délégation couvre les décisions techniques de mise en œuvre, de validation, de correction minimale et d’adaptation à l’environnement d’exécution, lorsque ces décisions restent compatibles avec le change OpenSpec, les règles du projet et le périmètre validé.

CGPT reçoit également délégation pour toute opération OpenSpec nécessaire à l’objectif validé : création, modification, synchronisation, validation, mise à jour des tâches et archivage. Ces opérations doivent rester strictement conformes aux spécifications OpenSpec préalablement validées, sans créer ni étendre un change hors périmètre.

En cas d’ambiguïté ou de divergence entre une règle générale et une contrainte propre à l’environnement, CGPT peut retenir l’interprétation la plus sûre, la plus restrictive et effectivement applicable, à condition de la tracer dans le rapport.

Chaque opération reste soumise à un mandat distinct, avec une cible unique, une décision corrélée et des preuves observées. CGPT doit signaler tout écart, échec ou incertitude.

CGPT est autorisé à générer localement des mots de passe aléatoires et éphémères lorsque leur emploi est strictement nécessaire à un test autorisé. Leur valeur ne doit jamais être lue, affichée, journalisée, transmise au modèle, enregistrée dans un fichier, ajoutée aux sources ou réutilisée après le test.

CGPT est également autorisé à générer localement des certificats et clés privées éphémères lorsque leur emploi est strictement nécessaire à un test autorisé. Les clés privées et certificats générés ne doivent jamais être lus, affichés, journalisés, transmis au modèle, enregistrés dans les sources ou réutilisés après le test ; ils doivent être supprimés avec les artefacts de test associés.

Cette délégation n’autorise pas l’extension du périmètre fonctionnel, l’accès aux secrets hors mécanismes sécurisés du protocole, les opérations destructives hors OpenSpec, les changements d’infrastructure, les commits, les push, ni les modifications de configuration hors du périmètre autorisé par le protocole. Ces actions requièrent une validation explicite distincte du développeur.


Applique les règles de sécurité, de lecture et de traçabilité pertinentes
du modèle `RSMP.md`, sans en
exécuter le workflow de reprise. Ce prompt est exclusivement un JOB 0 de
préparation.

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

## JOB 0

Préparer la première session de codage : `<SESSION NAME>`.

Ce prompt ne s'applique qu'à un projet à l'état spécificatif, sans implémentation ni session de codage déjà engagée. Si une implémentation a déjà commencé, l'agent orchestrateur s'arrête et le signale au développeur : il n'a pas de légitimité sur ce projet.

## Prompt de cadrage de l'agent de codage

Le développeur a fourni `PROMPTS/ACSP.md` à l'agent de codage de la session.
Avant de lui confier son premier mandat, l'orchestrateur s'assure qu'il a lu ce
prompt intégralement. `ACSP.md` encadre la session de l'agent de codage et
complète `AGENTS.md` ; il ne remplace pas les règles applicables au présent
prompt ni les décisions de l'orchestrateur.


## Déroulement obligatoire

1. Vérifier le feu vert explicite du développeur et les préconditions de `PROTOCOLE_PILOTAGE` avant tout mandat métier. Réutiliser un accord prouvé, toujours applicable et non révoqué sans le redemander ; sinon, demander uniquement cet accord ou les paramètres indispensables manquants. Les contrôles techniques ne valent pas validation du périmètre métier.
2. Après ce feu vert, l'agent de codage établit, sans écriture, l'état des prérequis nécessaires à la première session : documents de cadrage, OpenSpec, arborescence attendue, environnement, construction et validations.
3. Si une mise en place est nécessaire, l'agent orchestrateur soumet au développeur les prérequis, fichiers concernés, effets attendus et vérifications. Il attend son autorisation explicite avant toute écriture de prérequis. Sinon, il le constate explicitement.
4. Après la mise en place autorisée, ou lorsqu'elle n'est pas nécessaire, l'agent de codage vérifie les prérequis. Après une mise en place autorisée, il vérifie et amende le delta des deux documents existants et exploitables selon la section dédiée, dans le périmètre proposé et autorisé, dans le cadrage autonome, avec revue des preuves selon ACL. Il réalise ensuite, sans écriture, l'inventaire des spécifications et évolutions OpenSpec du projet.
5. L'agent orchestrateur ne sélectionne aucun change, ne crée ni ne modifie d’artefact OpenSpec hors prérequis autorisé et amendements conditionnels de `openspec/BATCH_CODES.md` selon la section dédiée, n’implémente aucun code et n’archive aucun change.
6. Il restitue les prérequis observés ou mis en place, les fichiers touchés, les validations exécutées et les incohérences éventuelles. Lorsque le projet est prêt, il invite explicitement le développeur à exécuter le prompt unifié `CISMP` pour démarrer le cycle `SPCMP → ISMP → RSMP`.

## Clôture du JOB 0

Le JOB 0 prépare les prérequis et n'implémente aucun code. Son contrat et
sa clôture technique suivent `PROTOCOLE_PILOTAGE` avec cette finalité.
Aucun critère technique ne doit imposer la réalisation ou l'archivage d'un
change ni la création artificielle de travail. Vérifier les prérequis et
les livrables autorisés avant la restitution.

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
