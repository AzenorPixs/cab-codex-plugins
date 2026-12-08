# Préparation de la Première Session de Codage — modèle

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

PPSC porte le contrat métier commun du couple : objectifs, périmètre,
conditions d’entrée, autorisations, paramètres métier, livrables, validations,
maintenance documentaire applicable et critères de réussite. PPSCP reprend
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

## Development Map et registre des codes de lot

Résoudre `ACL` dans le catalogue Actions de CAB et appliquer son « Contrat
ACL des prompts qui écrivent dans OpenSpec » au seul périmètre autorisé.
Respecter l’ordre de lecture, la stabilité des codes et des sous-lots,
la primauté des preuves et la maintenance conditionnelle des supports.
Intégrer les contrôles et les amendements nécessaires aux mandats concernés
et à leur revue. L’initialisation, l’attribution de codes et la convergence
globale suivent le rapport et la validation propres à ACL.

## Préférence d’environnement d’exécution

Pour les travaux hors tests, privilégier les accès autorisés par la plateforme. Pour les essais, le contrat commun impose l’atelier de test sous /tmp. Cette préférence ne remplace pas les autorisations, le sandbox ou les contrôles de sécurité imposés par l’environnement d’exécution.

## Autonomie en session directe

L’agent chargé du prompt réalise lui-même les opérations nécessaires au
périmètre explicitement validé et conserve les preuves de ses vérifications.
Il ne demande pas de nouvelle confirmation pour une décision technique déjà
couverte par ce périmètre. Les validations métier préalables restent requises.
Il n’instaure ni orchestrateur, ni mandat de pilotage, ni CAB en session directe.
Toute extension fonctionnelle, opération Git, accès à un secret ou modification
d’infrastructure hors autorisation conserve sa validation distincte.

Lorsqu’un test est nécessaire et autorisé dans ce périmètre, l’agent peut
générer localement les mots de passe aléatoires, certificats et clés privées
éphémères nécessaires. Leurs valeurs ne doivent jamais être lues par un outil
d’agent, affichées, journalisées, transmises au modèle, enregistrées dans les
sources ou réutilisées après le test. Les mots de passe générés ne sont pas
enregistrés dans un fichier ; les clés et certificats temporaires sont supprimés
avec les artefacts de test concernés. Aucune installation ni extension de
périmètre n’est autorisée par cette possibilité.

Appliquer les règles de sécurité, de lecture et de traçabilité pertinentes de
RSM, sans lancer son workflow de reprise. PPSC reste un JOB 0 de préparation.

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

# JOB 0 — Préparation de la première session de codage : <SESSION NAME>

Ce prompt s’applique uniquement à un projet à l’état spécificatif : aucune
implémentation ne doit être engagée. Si le projet contient déjà une
implémentation ou une session de codage commencée, arrête-toi et signale que ce
prompt n’a aucune légitimité sur ce projet.

1. Établis, en lecture seule, l’état des prérequis nécessaires à la première
   session de codage : cadrages, OpenSpec, structure attendue, environnement,
   construction et validations disponibles.
2. Si une mise en place est nécessaire, soumets au développeur les prérequis,
   fichiers, effets et validations proposés. Attends son autorisation explicite
   avant toute écriture de prérequis.
3. Après cette mise en place, ou immédiatement si elle est sans objet, vérifie
   les prérequis. Après une mise en place autorisée, vérifie et amende le delta
   des deux documents existants et exploitables selon la section dédiée, dans
   le périmètre proposé et autorisé. Réalise ensuite l’inventaire OpenSpec en
   lecture seule, sans écriture durant cet inventaire.
4. Ne sélectionne aucun change, ne crée ni ne modifie d’artefact OpenSpec hors
   prérequis autorisé et amendements conditionnels de `openspec/BATCH_CODES.md`
   selon la section dédiée, n’implémente aucun code et n’archive aucun change.
5. Restitue les prérequis observés ou mis en place, les fichiers touchés, les
   validations exécutées et les incohérences éventuelles. Lorsque le projet est
   prêt, invite explicitement le développeur à exécuter le prompt unifié
   `CISM` pour démarrer le cycle `SPCM → ISM → RSM`.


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
