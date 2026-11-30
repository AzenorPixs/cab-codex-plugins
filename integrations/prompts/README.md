# README.md - Prompts

Les sessions directes et pilotées suivent le même
[contrat de coordination](SESSION_COORDINATION.md) : propriétaire unique,
dépendances précises, preuves revalidées et pauses explicites.

Les sept prompts de codage utilisent CAB selon
[SESSION_COORDINATION.md](SESSION_COORDINATION.md)1.6 : profils directs SCM/CISM/ISM
et profils pilotés autonomes SCMP/CISMP/ISMP/ACSP, avec rattachement vérifié avant
codage. CAB indisponible suit l’exception ; le seul agrégat global SGS reste non
bloquant. Aucun fournisseur, modèle ou compte utilisateur n’est imposé.

## Statistiques automatiques CAB — livraison1.0.22

Le service CAB génère/amende les statistiques. Les fichiers locaux des changes
restent seuls maîtres, PG leur projection. Le global est une concaténation
actualisée automatiquement, sans prompt SGS ni rédaction/calcul LLM. Un change
ouvert sans session ne nécessite pas de fichier statistique individuel.

## Documents de référence

| Document | Rôle |
|---|---|
| [AGENTS.md](AGENTS.md) | Règles des agents, sources autorisées, ordre de lecture et validations |
| [PROJECT.md](PROJECT.md) | But, périmètre et responsabilités du référentiel |
| [TECHNICAL.md](TECHNICAL.md) | Organisation et contrats techniques des processus |
| [BUILD.md](BUILD.md) | Nature du livrable, utilisation et contrôles documentaires |
| [DEVOPS.md](DEVOPS.md) | Environnement observé, dossier des prompts et index |
| [DEVELOPMENT_MAP.md](DEVELOPMENT_MAP.md) | Cadrage de navigation : lots, changes actifs et archivés, dépendances et avancements vérifiables |
| CAB obligatoire pour le codage ; protocole via [AGENTS.md](AGENTS.md) pour les autres processus | Contrat et références applicables au profil retenu, sans fichier local imposé |

## Consultation des sources

Pour les seules sources nécessaires au périmètre autorisé, lire AGENTS.md,
puis PROJECT.md, TECHNICAL.md, BUILD.md, DEVOPS.md et DEVELOPMENT_MAP.md,
avant les spécifications et changes OpenSpec, les conventions, puis le code,
les tests et la documentation concernés. Le dossier des prompts et son index
sont résolus depuis DEVOPS.md du projet cible.

DEVELOPMENT_MAP.md fait partie des fichiers de cadrage à la racine du projet
cible. Cette synthèse de navigation et d’aide à la décision reste subordonnée
aux sources de vérité et aux preuves. Revérifier ses informations déterminantes
avant utilisation ; distinguer avancement documentaire, réalisabilité,
validation, livraison et activation.

Si la carte est absente, vide ou réduite à un squelette, y compris à son nom
et au nom du projet, le signaler et recommander [ACL](ACL.md), sans le lancer
automatiquement. Poursuivre le travail autorisé à partir des sources et preuves
accessibles. Un fichier illisible reste non vérifiable et ne vaut pas absence.
Toute création ou complétion globale attend la validation explicite prévue
par ACL ; les amendements ciblés d’une carte exploitable suivent les
autorisations du processus concerné.

## Utilisation du corpus

Résoudre et lire intégralement INDEX.md, puis le prompt associé au processus
explicitement demandé. Une session directe est réalisée par
l’agent chargé du prompt ; le pilotage relève des processus et préconditions
qui le prévoient. Consulter un prompt ou la cartographie ne lance aucune session.

Le livrable est le corpus documentaire, en UTF-8 avec fins de ligne LF.
Aucune chaîne de compilation, de packaging ou de déploiement propre
n’est définie pour le corpus. L’enregistrement dans le dépôt Git local et la
publication vers les dépôts distants configurés sont réalisés par l’agent de
codage en session directe et par l’agent orchestrateur en session pilotée,
sans délégation à l’agent de codage. Les autorisations et validations du
processus restent requises.
Les résultats Git locaux et distants sont rapportés séparément ; ces opérations
ne constituent pas une propagation vers les projets consommateurs.
Les contrôles documentaires et la qualification des processus en exécution
restent distincts, selon BUILD.md.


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
et conditions de réévaluation. Sous mandat autonome, le codeur qualifie dans
son cadrage ; seuls les arbitrages hors cadrage reviennent à l’orchestrateur. Les critères, permissions et décisions réservées sont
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

## Référentiel ACSP et délégation OpenSpec

Le cadrage de l'agent de codage piloté est [ACSP.md](ACSP.md), version 0.14,
résolu depuis DEVOPS.md et [l'index](INDEX.md). Les fichiers et modifications
OpenSpec sont proposés et explicitement validés dans le cadrage initial ;
le codeur reste autonome dans ce périmètre, sans auto-validation ni extension.
Les règles générales et le contrat CAB distribué conservent leur autorité ;
aucune copie locale consommateur ni modification de ce prompt ne lance de session.
