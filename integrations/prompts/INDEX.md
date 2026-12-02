# Index des prompts

Cet index recense tous les fichiers du dossier de prompts servit par CAB.
Les chemins de la colonne « Fichier » sont relatifs au dossier des prompts de CAB.
Chaque sigle est unique et peut être utilisé pour désigner rapidement le fichier correspondant.

## Prompts disponibles

| Sigle | Prompt | Fichier |
|---|---|---|
| `ACSP` | Agent de codage — session pilotée | `ACSP.md` |
| `ACL` | Codes de lot, Development Map et normalisation des sous-lots des changes actifs et archivés — mode direct | `ACL.md` |
| `ACSM` | Analyse de consistance des spécifications et audit ciblé d’un change — modèle | `ACSM.md` |
| `ACSMP` | Analyse de consistance des spécifications et audit ciblé d’un change — pilotée — modèle | `ACSMP.md` |
| `CGP` | Cohérence globale du projet | `CGP.md` |
| `CISM` | Cycle itératif des spécifications — modèle | `CISM.md` |
| `CISMP` | Cycle itératif piloté des spécifications — modèle | `CISMP.md` |
| `DOP` | Diagnostic et orientation du projet — modèle | `DOP.md` |
| `DOPP` | Diagnostic et orientation pilotés du projet — modèle | `DOPP.md` |
| `EDP` | Exploration du projet | `EDP.md` |
| `GSCM` | Analyse de couverture et préparation des changes manquants ; mode référentiel explicite — modèle | `GSCM.md` |
| `GSCMP` | Analyse de couverture et préparation des changes manquants ; mode référentiel explicite — pilotée — modèle | `GSCMP.md` |
| `ISM` | Implémentation des spécifications — modèle | `ISM.md` |
| `ISMP` | Implémentation des spécifications — pilotée — modèle | `ISMP.md` |
| `PPSC` | Préparation de la première session de codage — modèle | `PPSC.md` |
| `PPSCP` | Préparation de la première session de codage — pilotée — modèle | `PPSCP.md` |
| `RCAM` | Revalidation d’un change archivé — modèle | `RCAM.md` |
| `RCAMP` | Revalidation d’un change archivé — pilotée — modèle | `RCAMP.md` |
| `SPCM` | Sélection et préparation du prochain change OpenSpec — modèle | `SPCM.md` |
| `SPCMP` | Sélection et préparation pilotée du prochain change OpenSpec — modèle | `SPCMP.md` |
| `RDB` | Réévaluation des dépendances bloquantes des changes ouverts — lecture seule, mode direct | `RDB.md` |
| `RSM` | Reprise des spécifications — modèle | `RSM.md` |
| `RSMP` | Reprise des spécifications — pilotée — modèle | `RSMP.md` |
| `SCM` | Session de codage — modèle | `SCM.md` |
| `SCMP` | Session de codage — pilotée — modèle | `SCMP.md` |

Les statistiques appartiennent au service CAB installé. Les STATISTICS.md locaux
sont seuls maîtres, PostgreSQL leur projection. Le service synchronise les changes
et rapports sur édition locale et au moins quotidiennement, conserve les versions
et génère ou amende les rapports individuels et le global automatiquement.
Un change ouvert sans session de codage n’exige aucun rapport individuel.
Le LLM ne rédige ni ne calcule les statistiques et ne lance pas de moteur autonome.
Les périodes sont gérées par le codeur en autonomie ; exceptions et revue finale
seules sollicitent le parent. Les protections et effets incertains sont dans PG.

## Interface statistique CAB

Les statistiques appartiennent au service CAB installé. Les STATISTICS.md locaux
sont seuls maîtres, PostgreSQL leur projection. Le service synchronise les changes
et rapports sur édition locale et au moins quotidiennement, conserve les versions
et génère ou amende les rapports individuels et le global automatiquement.
Un change ouvert sans session de codage n’exige aucun rapport individuel.
Le LLM ne rédige ni ne calcule les statistiques et ne lance pas de moteur autonome.
Les périodes sont gérées par le codeur en autonomie ; exceptions et revue finale
seules sollicitent le parent. Les protections et effets incertains sont dans PG.

## Versions des sept prompts de codage — état courant

| Prompt | Mode CAB | Version propre |
| --- | --- | --- |
| SCM | direct | 0.1.1 |
| SCMP | piloté autonome | 0.1.1 |
| CISM | direct | 0.0.1 |
| CISMP | piloté autonome | 0.0.1 |
| ISM | direct | 0.0.1 |
| ISMP | piloté autonome | 0.0.1 |
| ACSP | piloté autonome | 0.0.1 |

SCM/SCMP/CISM/CISMP reçoivent ici leur première version explicite ; leurs
placeholders de journaux de session ne sont pas des versions du document.
Les variantes numérotées CISM/CISMP héritent du même contrat et conservent
leurs RUN et bornes de sélection ; le raccordement CAB ne les lance pas.

## Référence commune de coordination des sessions

[SESSION_COORDINATION.md](SESSION_COORDINATION.md), version 1.6, est une
référence non exécutable pour SCM/SCMP, CISM/CISMP, ISM/ISMP et ACSP.
Elle fixe les responsabilités et les frontières métier ; 
CAB distribué fournit son adaptateur et les profils obligatoires de ces sept prompts. Elle ne lance aucun prompt, service
ou pilotage et ne figure pas au catalogue des commandes exécutables.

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

## Référentiel du contrat de l'agent de codage piloté

`ACSP.md` est la source du cadrage codeur, résolue par l'entrée `ACSP` de cet
index depuis DEVOPS.md du projet cible. Les clauses de délégation OpenSpec
sont validées dans le cadrage initial ; l'accord couvre les écritures prévues
sans validation intermédiaire supplémentaire sous mandat autonome qualifié.
Une copie locale chez un consommateur ne devient pas le référentiel du prompt.
Les règles générales restent dans AGENTS.md et le protocole technique dans CAB.
