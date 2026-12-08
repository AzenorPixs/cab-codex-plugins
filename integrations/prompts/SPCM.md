# next-change-selection-model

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

Résoudre `ACL` dans le catalogue Actions de CAB et appliquer son « Contrat
ACL des prompts qui écrivent dans OpenSpec » au seul périmètre autorisé.
Respecter l’ordre de lecture, la stabilité des codes et des sous-lots,
la primauté des preuves et la maintenance conditionnelle des supports.
Intégrer les contrôles et les amendements nécessaires aux mandats concernés
et à leur revue. L’initialisation, l’attribution de codes et la convergence
globale suivent le rapport et la validation propres à ACL.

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
