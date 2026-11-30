# BUILD.md - Prompts

La coordination courante sous mandat autonome qualifié appartient au codeur.
Le parent traite les exceptions et la revue finale ; les profils historiques
gardent leur propriétaire jusqu’au transfert explicite. SESSION_COORDINATION.md
1.5 fait autorité pour cette branche, y compris sur les mentions historiques de relais.

La livraison inclut la référence non exécutable SESSION_COORDINATION.md et
les sept prompts versionnés. Sa CI/CD prompts est distincte de celle du projet
cab ; qualification documentaire et adoption réelle restent distinguées.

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

## Nature du livrable

Le livrable du projet est le référentiel de prompts Markdown et ses
documents de référence.

Aucune chaîne de compilation, de packaging ou de déploiement propre
n’est définie pour le corpus documentaire actuel.

## Enregistrement et synchronisation Git

CAB réalise les commits et publications autorisés et en fournit les reçus.
L’agent direct ou l’orchestrateur pilote communique leurs résultats observés.
La modification du corpus ne déclenche aucune propagation aux consommateurs.

## Utilisation

Les agents consultent le référentiel dans l’emplacement accessible
à leur environnement. Le dossier de prompts et son index sont indiqués
dans DEVOPS.md du projet concerné.

Pour les sources nécessaires au périmètre autorisé, suivre l’ordre de lecture
d’AGENTS.md : PROJECT.md, TECHNICAL.md, BUILD.md, DEVOPS.md, puis
DEVELOPMENT_MAP.md à la racine du projet cible, avant les sources OpenSpec,
les conventions et le code ou la documentation concernés.
La cartographie fait partie des cadrages de navigation et d’aide à la décision ;
elle reste subordonnée aux sources de vérité et aux preuves applicables.
Sa consultation respecte les préconditions du processus choisi.

Les prérequis d’exécution dépendent du prompt choisi. La présence
d’OpenSpec, d’OpenCode ou de CAB dans un processus ne constitue pas
une étape de construction du référentiel.

## Contrôles documentaires

Pour une modification autorisée, les contrôles portent sur les fichiers
concernés et leurs relations : encodage UTF-8, fins de ligne LF,
correspondance entre sigles et fichiers, références, paramètres,
préconditions, autorisations et conditions de terminaison.

Ces contrôles incluent la place de DEVELOPMENT_MAP.md parmi les cadrages,
sa lecture après DEVOPS.md et avant OpenSpec, et la cohérence de ses
informations concernées avec les sources et preuves accessibles.
Si la carte est absente, vide ou réduite à un squelette, le signaler et
recommander ACL sans le lancer automatiquement ; poursuivre le travail
autorisé sans créer ni remplir la carte. Sa création ou sa complétion globale
attend la validation explicite prévue par ACL ; ses amendements ciblés
restent soumis aux autorisations du processus applicable.

Les contrôles applicables sont rapportés avec leur résultat réel.
Aucune suite automatisée de qualification du corpus n’est actuellement
définie dans le référentiel.

## Qualification des processus

La cohérence documentaire d’un prompt et sa qualification en exécution
sont deux niveaux de preuve distincts.

Une qualification opérationnelle nécessite un périmètre explicite,
un environnement adapté et des critères observables. Elle relève
d’une session distincte de l’exploration documentaire.


## Unités développables et coordination CISM/CISMP

Le contrat [CISM](CISM.md#unités-développables-et-autonomie-dans-le-change)
privilégie une unité de réalisation validable et les prérequis débloquants.
[CISMP](CISMP.md#application-pilotée-des-unités-développables-et-de-la-coordination)
l’applique avec les mandats et validations du pilotage. Les choix techniques
internes sont autonomes dans le périmètre adopté ; réservations effectives,
décisions développeur et capacités de coordination disponibles restent vérifiées.

## Qualification des dépendances par phase

Les contrôles documentaires vérifient aussi la distinction entre réalisation
locale sur contrat validé et intégration différée, la justification d'un blocage
global et la conservation des critères, permissions et réservations. Les cas
couvrent fournisseur absent avec contrat disponible, contrat à arbitrer,
condition inconnue, dépendance transitive et tâche partiellement réalisée.
Cette qualification du corpus ne prouve pas l'exécution de futures sessions.

## Contrôle de la qualification argumentée

La revue des cinq prompts CISM/CISMP, ISM/ISMP et ACSP vérifie les trois
qualifications par opération/phase, les sources, risques et conditions de
réévaluation, ainsi que la validation de l'orchestrateur en pilotage. Elle
couvre les quinze scénarios du change `classify-coding-dependency-necessity`
et a vérifié que SCM/SCMP restaient inchangés pour cette livraison historique.
La classification formelle reste exclue de SCM/SCMP ; leur méthode de décision
évolue séparément dans `apply-coding-change-decision-method`.
La validation documentaire ne prouve pas le comportement de tous les LLM.

## Vérification du cadrage ACSP

Pour CISMP et ISMP, vérifier la résolution via DEVOPS.md, le contenu intégral
transmis, les preuves corrélées avant mandat métier, une nouvelle session et
la reprise, puis le contrôle d'application. La revue vérifie également les
cas de source absente, transmission tronquée et accusé insuffisant. Le contrat
n'impose aucun transport ; la qualification documentaire ne prouve pas le
chargement réel d'une session codeur passée ou future.

## Contrôle de la méthode de décision

Vérifier les onze versions incrémentées, les renvois à la seule méthode SCM,
les fiches et le classement séparant prérequis actuels et finalisation, la
source et la portée des contrats, les relations sans prérequis courant et
l'autorité du parent ACSP. Revoir douze cas documentaires, puis les liens,
UTF-8/LF, le périmètre et OpenSpec strict. Ces contrôles ne constituent ni
une exécution des futures sessions LLM ni une qualification consommateur.
Les autonomies de sélection et les décisions terminales propres aux parents
restent vérifiées séparément des trois qualifications.

## Régression documentaire : entrée en réalisation

Revoir la condition d’entrée de CISM, ses étapes JOB 1/JOB 2 et leur adaptation
CISMP, ainsi que les renvois ISM/ISMP et ACSP, sur les cas suivants :

| Cas | Comportement attendu |
|---|---|
| Deux candidats prioritaires empêchés, unité utile ailleurs | Élargir puis retenir l’unité réalisable selon l’autorité du prompt |
| Unité locale réalisable, intégration finale indisponible | Réaliser et vérifier l’unité ; change ouvert, archivage différé |
| Limite à un change et aucun change entièrement archivable | La limite ne retire pas l’admissibilité d’une unité locale utile |
| Inventaire complet mais exclusions fondées sur « non archivable » | Corriger ces exclusions avant de conclure à l’absence d’unité |
| Profil explicite demandé, banc recommandé et sondes autorisées | Examiner ce banc sans question préalable ; choisir dans l’autonomie technique |
| Choix de coffre modifiant un contrat public ou réservé au développeur | Documenter les vérifications, la contrainte source et la recommandation avant arbitrage |
| Sonde impossible, réservation exclusive ou permission absente | Ne pas inventer la disponibilité ni contourner la protection ; examiner les autres opérations |
| SCM/SCMP avec dépendance nécessaire | Conserver l’objectif, traiter la dépendance autorisée et soumettre l’extension nécessaire |
| Unité admissible trouvée et autres changes non détaillés | Terminer la sélection sans comparaison globale et engager le mandat autorisé |
| Première correction validée, autres tâches accessibles dans le change | Poursuivre sans attendre une relance du développeur |
| Banc local sans service, LXC autorisé avec préparation possible | Utiliser la voie LXC autorisée et rapporter sa portée de preuve exacte |
| Codeur propose un arrêt sur la seule dépendance à une brique absente | Exiger opérations empêchées, preuves, alternatives et épuisement réel ; poursuivre si une unité demeure |
| Contrat et preuves encore valides à la reprise | Réutiliser les références sans nouvelle analyse complète du catalogue |

Ces cas vérifient la cohérence du corpus. Leur revue documentaire ne prouve
ni le contenu d’un inventaire consommateur, ni la faisabilité de N02 dans Pixs,
ni le comportement d’une future session LLM. Une qualification opérationnelle
reste distincte et nécessite des traces de la source réellement chargée,
des décisions prises, des mandats et de leurs résultats.
