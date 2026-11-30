# PROJECT.md - Prompts

La coordination courante sous mandat autonome qualifié appartient au codeur.
Le parent traite les exceptions et la revue finale ; les profils historiques
gardent leur propriétaire jusqu’au transfert explicite. SESSION_COORDINATION.md
1.5 fait autorité pour cette branche, y compris sur les mentions historiques de relais.

Le contrat métier commun de coordination appartient à ce projet dans
[SESSION_COORDINATION.md](SESSION_COORDINATION.md). Les sept prompts de codage
le chargent ; le projet cab fournit séparément son adaptateur technique.

Les sept prompts de codage utilisent CAB selon
[SESSION_COORDINATION.md](SESSION_COORDINATION.md)1.6 : profils directs SCM/CISM/ISM
et profils pilotés autonomes SCMP/CISMP/ISMP/ACSP, avec rattachement vérifié avant
codage. CAB indisponible suit l’exception ; le seul agrégat global SGS reste non
bloquant. Aucun fournisseur, modèle ou compte utilisateur n’est imposé.

Sauf restriction explicite, SCM/SCMP autorisent la livraison du seul
périmètre validé et indexé par CAB pour la session. Les autres prompts exigent
une demande explicite avant commit ou livraison. La validation du périmètre
n’absorbe aucun fichier préexistant ou appartenant à un autre RUN. Le parcours est défini dans
[SESSION_COORDINATION.md](SESSION_COORDINATION.md).

## Statistiques déléguées à CAB — livraison prompts 1.0.22

Les statistiques appartiennent au service CAB installé. Les STATISTICS.md locaux
sont seuls maîtres, PostgreSQL leur projection. Le service synchronise les changes
et rapports sur édition locale et au moins quotidiennement, conserve les versions
et génère ou amende les rapports individuels et le global automatiquement.
Un change ouvert sans session de codage n’exige aucun rapport individuel.
Le LLM ne rédige ni ne calcule les statistiques et ne lance pas de moteur autonome.
Les périodes sont gérées par le codeur en autonomie ; exceptions et revue finale
seules sollicitent le parent. Les protections et effets incertains sont dans PG.

## Objet

Pixs PROMPTS est un référentiel commun de prompts réutilisables dans
plusieurs projets. Son livrable est un corpus de documents Markdown
décrivant des processus de travail pour les agents LLM.

Le corpus ne comporte pas de chaîne de compilation, de packaging ou de
déploiement propre. L’enregistrement dans le dépôt Git local et la publication
vers les dépôts distants configurés sont réalisés par l’agent de codage en
session directe et par l’agent orchestrateur en session pilotée, sans délégation
à l’agent de codage. Les autorisations et validations du processus restent requises.

## Acteurs et usages

Le développeur choisit le processus demandé, précise son objectif et
conserve les décisions qui lui sont réservées.

L’agent chargé du prompt applique son contrat dans le projet concerné :
sources autorisées, préconditions, périmètre, validations et restitution.

Lorsqu’un pilotage est explicitement demandé, l’orchestrateur définit les
mandats et vérifie les preuves ; l’agent de codage réalise les seules
opérations autorisées.

## Capacités du référentiel

Le catalogue couvre l’exploration, le diagnostic, la cohérence documentaire,
l’analyse et la reprise des spécifications, la préparation des changes,
le codage direct ou piloté, les cycles itératifs et la revalidation
des archives.

INDEX.md associe chaque sigle à son fichier et décrit les principales
distinctions entre processus.

## Organisation et responsabilités

AGENTS.md définit les règles applicables aux agents.
PROJECT.md porte le but et le périmètre du référentiel.
TECHNICAL.md décrit son organisation et ses contrats techniques.
BUILD.md précise le statut de construction et de distribution du corpus.
DEVOPS.md décrit l’environnement observé et les emplacements des prompts.
DEVELOPMENT_MAP.md fait partie des fichiers de cadrage : il synthétise les
lots, changes actifs et archivés, dépendances et avancements vérifiables.
Pour les sept prompts de codage, CAB distribué fournit le protocole obligatoire ;
les autres processus résolvent leur protocole via AGENTS.md. Les références suivent
le profil retenu ; ce contrat n’impose pas un nom de fichier local.

La cartographie aide à naviguer dans le projet et à orienter les travaux.
Elle est consultée après DEVOPS.md et avant les spécifications et changes
OpenSpec, selon l’ordre de lecture d’AGENTS.md. Elle reste subordonnée aux
sources de vérité et aux preuves ; ses informations déterminantes sont
revérifiées avant utilisation. Elle distingue l’avancement documentaire,
la réalisabilité, la validation, la livraison et l’activation.

Les spécifications et changes propres au référentiel relèvent
d’openspec/. Les opérations OpenSpec décrites dans les prompts
s’appliquent au projet dans lequel le processus est exécuté.

## Limites

La présence d’un prompt ne prouve ni sa qualification opérationnelle,
ni la disponibilité de ses intégrations, ni l’autorisation de l’exécuter.

La liste des projets consommateurs et la portée des clauses particulières
à certains projets restent à préciser.


## Unités développables et coordination CISM/CISMP

Le contrat [CISM](CISM.md#unités-développables-et-autonomie-dans-le-change)
privilégie une unité de réalisation validable et les prérequis débloquants.
[CISMP](CISMP.md#application-pilotée-des-unités-développables-et-de-la-coordination)
l’applique avec les mandats et validations du pilotage. Les choix techniques
internes sont autonomes dans le périmètre adopté ; réservations effectives,
décisions développeur et capacités de coordination disponibles restent vérifiées.

## Dépendances limitées aux opérations concernées

Le contrat de [SCM](SCM.md#portée-opérationnelle-des-dépendances), partagé
avec les autres prompts concernés, distingue conception, réalisation, tests
locaux, intégration et validation finale. Un fournisseur absent ne bloque que
les opérations qui le consomment. Le code et les tests locaux peuvent avancer
sur contrat validé ; les preuves d'intégration et critères globaux restent
explicitement en attente. Avant blocage global, examiner les tâches, parties
utiles et prérequis internes autorisés, sans inventer de contrat ni contourner
permission ou réservation. [ACL](ACL.md#5-dépendances-et-interdépendances) et
[RDB](RDB.md#2-comparaison-des-dépendances-passées-et-actuelles) appliquent cette
analyse sans autoriser d'implémentation.

## Nécessité des dépendances dans les cinq prompts de codage

[CISM](CISM.md#qualification-argumentée-de-la-nécessité-des-dépendances),
CISMP, ISM, ISMP et leur codeur ACSP qualifient chaque besoin par
opération et phase :
`OBLIGATOIRE MAINTENANT`, `DIFFÉRABLE` ou `À DÉTERMINER`. Cette appréciation
sourcée reste distincte de la disponibilité ; elle précise contrôles, risques
et conditions de réévaluation. En pilotage, l'orchestrateur valide la décision
proposée par le codeur. Les critères, permissions et décisions réservées sont
conservés. SCM/SCMP et les autres invocations autonomes restent exclus de cette
classification ; les sous-jobs autorisés de CISM/CISMP conservent leur contrat.

## Cadrage ACSP du codeur en CISMP et ISMP

[CISMP](CISMP.md#prompt-de-cadrage-de-lagent-de-codage) et
[ISMP](ISMP.md#prompt-de-cadrage-de-lagent-de-codage) font résoudre ACSP depuis
le dossier et l'index déclarés dans DEVOPS.md. L'orchestrateur transmet la
source intégrale à chaque nouvelle session codeur et vérifie son chargement
sur des traces corrélées avant le premier mandat métier. Chemin, version,
empreinte et longueur source identifient le cadrage actif ; un simple accusé
ne suffit pas. Reprise, modification de source et comptes rendus donnent lieu
aux contrôles prévus, via les mécanismes du protocole du projet.

## Méthode de décision des changes

La [méthode commune](SCM.md#méthode-de-décision-par-candidat) fournit une fiche
par candidat : unité utile, résultat et critères locaux, prérequis actuels et
preuves, phases différées, autorisations, risques et décision motivée.
SCM/SCMP, CISM/CISMP, ISM/ISMP, ACSP, SPCM/SPCMP, ACL et RDB la consultent
sans importer les permissions ou la CI/CD de SCM. Le classement distingue
prérequis actuels et finalisation ; une relation sans critère consommateur
courant ne crée aucune obligation future. Contrats et doubles gardent leur
portée exacte. ACSP suit les décisions terminales du parent et applique les
trois qualifications seulement dans les pilotages CISMP/ISMP.
SCM/SCMP appliquent cette méthode aux unités et dépendances d’un objectif
déjà défini, sans choisir de change de remplacement. La recherche élargie
avant absence de candidat relève de CISM/CISMP et ISM/ISMP.
L’entrée en réalisation repose sur une unité utile vérifiable, jamais sur la
possibilité d’archiver tout le change dans l’invocation. Une inconnue vérifiable
est investiguée ; un détail technique interne est résolu dans l’autonomie du
mandat. Seules les décisions réellement réservées nécessitent un arbitrage.
La sélection s’arrête à une unité admissible compatible avec les priorités
impératives ; le détail du catalogue n’est pas un préalable au codage. Après
adoption, poursuivre toutes les unités accessibles, utiliser les bancs déjà
autorisés et réutiliser les preuves valides. Avant pause ou arrêt pour dépendance,
présenter le bilan argumenté de l’[obligation de réalisation](CISM.md#obligation-de-réalisation-et-justification-dune-interruption),
avec impossibilité actuelle, alternatives examinées et décision développeur.
