# orchestrated-archived-change-revalidation-model

Version : 0.0.5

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

Résoudre `RCAM` dans le catalogue Actions de CAB,
puis le lire intégralement avant le premier mandat métier. RCAM est la source
du contrat métier commun, y compris ses conditions d’entrée, autorisations,
paramètres métier, livrables, validations, maintenance documentaire
applicable et critères de réussite. Ses références méthodologiques conservent
leur portée et ne lancent aucun autre workflow.

RCAMP adapte uniquement les acteurs, mandats, réservations, preuves techniques,
état de reprise, paramètres techniques de session et clôture technique selon
`PROTOCOLE_PILOTAGE`. Ces adaptations ne créent aucune autorisation métier.
Les rappels ci-dessous ne constituent pas un contrat métier distinct. Une
divergence avec RCAM est signalée avant l’action concernée ; elle n’est pas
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

Résoudre `ACL` dans le catalogue Actions de CAB et appliquer son « Contrat
ACL des prompts qui écrivent dans OpenSpec » au seul périmètre autorisé.
Respecter l’ordre de lecture, la stabilité des codes et des sous-lots,
la primauté des preuves et la maintenance conditionnelle des supports.
Intégrer les contrôles et les amendements nécessaires aux mandats concernés
et à leur revue. L’initialisation, l’attribution de codes et la convergence
globale suivent le rapport et la validation propres à ACL.

## Lecture intégrale, références et priorité

Lorsqu’un sigle de prompt est demandé, lire intégralement `PROMPTS/INDEX.md`,
résoudre le fichier associé, puis lire ce fichier intégralement avant toute
analyse, délégation ou action. Une citation, une analyse ou une modification
de ce prompt ne lance aucun RUN.

Lire intégralement RCAM et appliquer ses sections 1 à 8 comme contrat
métier de revalidation. Sa règle d'exécution directe est remplacée ici par
le pilotage défini dans `PROTOCOLE_PILOTAGE`. Aucune procédure technique
n'est héritée d'un autre prompt. Ces lectures ne lancent aucun sous-job.

Le présent prompt et le contrat commun `RCAM` remplacent toutes les clauses
de CISMP qui sélectionnent un nouveau change, implémentent, corrigent,
cochent des tâches, synchronisent des spécifications, archivent ou poursuivent
un cycle global. Aucun sous-job `SPCMP`, `ISMP` ou `RSMP` n’est lancé.
Une incohérence constatée est rapportée et ne déclenche aucune correction.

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

<SESSION NAME> = RCAMP<N> - revalidation de <CHANGE ARCHIVÉ>
<CHANGE ARCHIVÉ> = à demander au développeur si absent de l’invocation
<RUN ID> = identité native propre à cette revalidation
<DOSSIER SORTIE> = output/rcamp/<run_id>/
<AGENT ORCHESTRATEUR> = agent qui reçoit la demande du développeur
<AGENT CODAGE> = résolu selon PROTOCOLE_PILOTAGE
<ENVIRONNEMENT AGENT CODAGE> = à vérifier dans l’environnement réel
<VERSION> = 0.4

---

# JOB — Revalidation pilotée d’un change archivé : <SESSION NAME>

## 1. Cible et feu vert conditionnel

Appliquer d'abord la section 1 de RCAM. Si aucune cible explicite n'est
fournie, demander le nom complet du change archivé à revalider et attendre
sa résolution sans ambiguïté avant tout pilotage, test ou écriture de livrable.

L'invocation explicite de RCAMP et l'identification de la cible valent feu
vert conditionnel pour ce seul audit après réussite des préconditions de
`PROTOCOLE_PILOTAGE`. Ne pas redemander un accord prouvé, applicable et
non révoqué. Le nom du change n'autorise aucune correction, nouvel archivage
ou extension du périmètre.

## 2. Identité et contrat de revalidation

Vérifier la racine réelle, la session et la cible selon
`PROTOCOLE_PILOTAGE`, en appliquant le noyau du protocole et le mandat CAB.
Ouvrir un RUN piloté de revalidation avec `RCAMP` dans le cadrage et vérifier
la révision du mandat `CAB` enregistrée à l’ouverture.
Utiliser les étapes 1 Initialisation, 7 Vérifications, 8 Revue,
10 Nettoyage et 12 Clôture. Transmettre intégralement ACSP, RCAMP et le contrat
métier de RCAM avant le premier mandat. Les restrictions d'audit priment
sur toute instruction générique d'implémentation.

Protéger la cible archivée et son intention de revalidation selon le protocole,
sans créer de change actif ni déplacer l'archive pour satisfaire un outil.
Déclarer les sources en lecture, le seul fichier statistique retenu et les
livrables en écriture, ainsi que les ressources de test nécessaires. Déclarer
aussi séparément `DEVELOPMENT_MAP.md` et `openspec/BATCH_CODES.md` lorsqu’un
amendement conditionnel est nécessaire selon la section dédiée ; chaque fichier
est cadré selon ACL et le profil actif, sans écriture pendant
l’inventaire en lecture seule. Le contrôle final distingue ces amendements
justifiés des différences inattendues, selon RCAM. Après vérification des
statistiques du change, consulter le reçu de génération CAB du global dérivé, sans transaction statistique ni rédaction par le LLM.
En cas de conflit, conserver cette même cible. Une incompatibilité prouvée
est rapportée sans modification d'infrastructure destinée à la contourner.

Les critères du contrat portent sur les tâches examinées, les tests, les
preuves, les livrables et la préservation de l'archive hors statistiques.
Aucun critère ne réclame un nouvel archivage, des tâches historiques cochées
ou l'absence globale de travail restant. Les prévols et la récupération
suivent exclusivement le protocole du projet.

## 3. Mandats d’audit et tests

Appliquer les sections 2 à 5 de `RCAM` à la seule archive réservée.
L’orchestrateur mandate l’inventaire, l’état initial, l’examen de chaque tâche
et les tests applicables. Il contrôle les preuves et les verdicts ; le dispositif de transport
ne prend aucune décision métier à sa place.

Avant chaque opération soumise à permission, présenter un mandat exact et
les effets déclarés selon `PROTOCOLE_PILOTAGE`. Conserver sa décision
et ses preuves corrélées ; une permission ne couvre aucune autre opération.
Employer les exécutables déclarés dans les cadrages d’environnement applicables.

Les mandats d’inventaire restent en lecture seule selon le verrou technique
du protocole. Les tests peuvent produire seulement les effets autorisés par
RCAM et déclarés dans leur manifeste. Transmettre à l’agent les autorisations
PostgreSQL et navigateur sans valeur secrète. Ne pas confondre analyse en
lecture seule et test produisant des artefacts ou utilisant une base de test.
Toutes les écritures de test restent dans l’atelier CAB sous /tmp à l’étape 7.

Un écart fonctionnel ou un test en échec devient une preuve d’audit. Continuer
les tâches indépendantes sans correction, sans déclencher `RSMP` et sans
relancer indéfiniment un échec reproductible. Une permission refusée ou non
corrélée suspend l’opération concernée ; elle ne permet aucun contournement.
Documenter les contrôles impossibles comme `NON VÉRIFIABLE` lorsque l’audit
peut néanmoins être achevé dans son périmètre.

## 4. Bilan et statistiques sous mandat distinct

Appliquer la section 7 de `RCAM` pour le bilan, avec
`<DOSSIER SORTIE> = output/rcamp/<run_id>/`. Produire le bilan tâche par tâche
dans `REVALIDATION.md`, sans écrire dans `tasks.md`.

Pour les statistiques de la revalidation ciblée, appliquer « Statistiques des
sessions pilotées » de `PROTOCOLE_PILOTAGE` : ce protocole porte seul la
procédure d'amendement ou de création, la collecte, les mandats et les contrôles.
La revalidation conserve les autorisations et limites métier de `RCAM`.

Conserver un état stable du code et de l’archive pendant les vérifications.
Si des écritures sont prévues, appliquer les protections et procédures de
publication de `PROTOCOLE_PILOTAGE` pour les seuls livrables autorisés.
Aucune synchronisation ou opération d'archivage n'est ainsi autorisée.
Vérifier les empreintes et revalider seulement les preuves affectées par un
changement de référence. Ne pas inventer de publication réussie ; si le
contrat technique exige un archivage pour cette livraison, signaler son
incompatibilité et demander la décision nécessaire sans contourner le gate.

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

## 5. Persistance et récupération

Le seul checkpoint est `output/rcamp/<run_id>/state.json`. Il comprend au
minimum `run_id`, `prompt`, `project_root`, `session_id`, `job_id`,
`change_id`, le chemin d’archive résolu, la version de réservation, `etat`,
`dernier_jalon_prouve`, `mandat_courant`, `terminal_gate`,
`prochaine_action`, `updated_at` et les références de preuves et d’amendements.
Les identifiants inconnus valent `null` ; aucun secret n’y est enregistré.
Seul l’orchestrateur met à jour ce checkpoint.

À chaque reprise, réconcilier la cible, les accords applicables, OpenSpec,
le pilotage, ses événements natifs, les empreintes et les livrables avant de reprendre le
premier jalon non prouvé. Ne pas créer un autre RUN pour la même reprise,
écraser un autre checkpoint, rejouer une permission consommée ou dupliquer
un amendement statistique déjà observé. Conserver les preuves encore valides.

En cas d'attente ou d'incident, appliquer la récupération prévue par
`PROTOCOLE_PILOTAGE`, après réconciliation des effets et permissions.
Préserver la cible, les preuves et les ressources des autres sessions.

Ne pas conclure au blocage terminal pour une simple attente opérationnelle.
Un risque, une écriture hors périmètre, une incompatibilité technique établie
ou une récupération sûre échouée impose en revanche un bilan `BLOQUÉ` avec
la décision indispensable. Une erreur dans les statistiques fait reprendre
seulement ce livrable ; elle ne relance ni archivage ni audit déjà prouvé.

Pendant une attente, traiter des événements de pilotage et les rapports, maintenir les cadences du
protocole et appliquer les pauses interruptibles du protocole.
Une attente de validation humaine n’autorise aucune opération dépendante.
Le checkpoint ne crée aucune automatisation de réveil ou de supervision.

## 6. Clôture propre au RUN de revalidation

Appliquer les critères de la section 8 de `RCAM`. `TERMINÉ` signifie que
l’audit du seul change demandé et ses livrables sont complets, même avec
des écarts ou limites documentés. Ne pas exiger l’absence d’autres changes
actifs ou la réussite de toutes les tâches pour clore cet audit. Ne pas
présenter sa clôture comme une conformité intégrale du change.

Avant toute restitution finale, vérifier les résultats réels, le rapport,
les statistiques amendées ou créées, la préservation de l’archive hors
statistiques et l’absence de correction du code, des tests et des spécifications.
Vérifier aussi les seuls amendements conditionnels de la cartographie et du
registre, ou motiver leur absence selon la section dédiée. Restituer aussi l’état de la maintenance du `STATISTICS.md` global selon
le contrat statistique CAB, y compris toute absence ou impossibilité, sans bloquer la clôture
pour ce seul motif. Traiter le dernier
rapport de l’agent de codage,
clôturer les mandats et résoudre les permissions natives du seul RUN.

Avant l’étape 12, obtenir et valider le reçu de l’étape 10 Nettoyage pour ce
RUN. Il doit attester la restitution de toutes les ressources de test,
y compris celles des essais échoués. Préserver les services et ressources
partagés lors de la clôture.
Aucune affirmation de l'agent ou ancienne preuve ne remplace les contrôles
actuels. Ne déclarer la réussite que lorsque ces contrôles et les livrables
requis sont prouvés dans le tour courant.
Si la clôture reste impossible, conserver un état de reprise factuel sans
annoncer une réussite ou un pilotage actif après son interruption.

Restituer les totaux par verdict, les écarts, les tests, les limites et les
liens des livrables. Ne pas sélectionner
un autre change ni appliquer les corrections proposées. Leur périmètre
nécessite une validation explicite et distincte du développeur.

---
Version : <VERSION>
