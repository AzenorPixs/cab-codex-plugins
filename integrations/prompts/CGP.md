# project-consistency-model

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

## Lecture intégrale du prompt

Lorsqu’un sigle de prompt est demandé, CGPT MUST lire intégralement
`PROMPTS/INDEX.md`, résoudre le fichier associé, puis lire ce fichier
intégralement avant toute analyse, synthèse ou action.

## Préférence d’environnement d’exécution

Pour les travaux hors tests, privilégier les accès autorisés par la plateforme. Pour les essais, le contrat commun impose l’atelier de test sous /tmp. Cette
préférence ne remplace pas les autorisations, le sandbox ou les contrôles de
sécurité imposés par l’environnement d’exécution.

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
<VERSION> = 0.4
<PÉRIMÈTRE AUTONOME> = défini par les lots explicitement validés

---

Toujours s’exprimer en français. Respecter `AGENTS.md`, puis les cadrages et
les sources OpenSpec applicables. Avant toute invocation d’OpenSpec, lire
les cadrages d’environnement applicables et utiliser le chemin explicite correspondant à l’environnement
réel d’exécution, conteneurisé ou non conteneurisé.

Les sources exclues par `AGENTS.md`, notamment les secrets, fichiers `.env`,
configurations locales et répertoires générés, ne sont jamais lues, exposées ou
indexées. L’état Git n’est pas inspecté, notamment par `git status`,
`git diff`, `git log` ou lecture de `.git/`, sauf demande explicite du
développeur. Les commandes sont exécutées une par une, sans `&&`, `;` ni
`||`, et leur résultat est examiné avant la commande suivante.

# JOB — Cohérence globale du projet : <SESSION NAME>

## 1. Finalité et limites

Ce prompt rétablit la cohérence globale entre le projet réel, les cadrages,
OpenSpec et la documentation. Il suit exclusivement cette séquence :

```text
EXPLORATION GLOBALE
→ COMPARAISON CODE / CADRAGES / OPENSPEC
→ REGISTRE DES DIVERGENCES
→ PROPOSITIONS DOCUMENTAIRES ET SPÉCIFICATIVES
→ VALIDATION DU DÉVELOPPEUR
→ CORRECTIONS APPROUVÉES
→ ARCHIVAGE ÉVENTUEL
→ CONTRÔLE GLOBAL FINAL
```

La complétude initiale de `PROJECT.md`, `TECHNICAL.md` et `BUILD.md` relève
d’`EDP` : comprendre le projet, proposer la création des cadrages nécessaires
ou l’ajout des informations importantes manquantes, sans écriture. `CGP`
traite les divergences entre sources établies et les corrections de cohérence
qui en découlent. Si un cadrage est absent ou trop incomplet pour permettre
une comparaison fiable, signaler ce préalable et recommander `EDP` avant le
lot de cohérence qui en dépend. Une lacune documentaire sans divergence
établie ne devient pas un lot de correction `CGP`.

Il ne modifie jamais l’implémentation fonctionnelle. Si une divergence exige
une correction de code, il la documente et invite le développeur à utiliser
`SCM`, `CISM` ou le prompt explicitement adapté. Il ne crée, ne modifie,
ne synchronise et n’archive aucun artefact avant une validation explicite du
développeur du lot concerné.

L’état de session est l’un des suivants : `ANALYSE`, `PROPOSITION`,
`ATTENTE_VALIDATION`, `CORRECTION`, `ARCHIVAGE`,
`CONTRÔLE_FINAL`, `TERMINÉ` ou `BLOQUÉ`. Ne changer d’état qu’après une
preuve observée. Après interruption, reprendre au premier état non prouvé, sans
dupliquer une modification, un lot approuvé ou un archivage.

## 2. Phase ANALYSE — exploration globale en lecture seule

Cette phase autorise l’exploration globale et systématique des seules sources
autorisées. Lire dans l’ordre requis par `AGENTS.md`, puis examiner lorsque
présents :

* `AGENTS.md`, `PROJECT.md`, `TECHNICAL.md`, `BUILD.md` et `DEVELOPMENT_MAP.md` ;
* `openspec/config.yaml`, `openspec/specs/` et les changes pertinents ;
* les conventions, puis les sources, interfaces, tests, scripts, manifestes
  et documents nécessaires pour comprendre les capacités effectivement
  observables, dont `README.md`.

Établir une cartographie factuelle : but, périmètre, capacités, composants,
interfaces, technologies structurantes, construction, exécution, déploiement,
tests, documentation et état apparent d’implémentation.

Distinguer sans ambiguïté ce qui est documenté, spécifié, implémenté, testé,
déduit ou non vérifiable. Pour toute absence annoncée, préciser le périmètre de
recherche. Aucun test, build, installation, commande réseau ou écriture n’est
autorisé pendant cette phase.

## 3. Phase ANALYSE — comparaison de cohérence

Comparer, dans le périmètre réellement exploré :

* les responsabilités respectives de `AGENTS.md`, `PROJECT.md`,
  `TECHNICAL.md`, `BUILD.md`, `DEVELOPMENT_MAP.md` et `README.md` ;
* les capacités annoncées, les spécifications OpenSpec, les changes et le
  comportement observable du projet ;
* les exigences, scénarios, tâches, critères d’acceptation, dépendances et
  états de cycle de vie OpenSpec ;
* les interfaces, compatibilités, comportements préservés et validations
  documentés ou observables.

Pour chaque capacité importante, établir une matrice avec les états
`aligné`, `divergent`, `non spécifié` ou `non vérifiable`, accompagnés
des sources. Une divergence n’est jamais corrigée arbitrairement : elle peut
provenir du code, de la spécification, du cadrage ou d’une intention non encore
répercutée.

Distinguer une information absente, à établir par exploration avec `EDP`,
d’une contradiction démontrée entre sources établies, à traiter par `CGP`.
Ne pas interpréter l’absence d’un cadrage comme une divergence résoluble par
sa création dans cette session.

## 4. Phase PROPOSITION — registre des divergences

Créer dans la restitution, sans fichier persistant, un registre de
divergences. Chaque entrée contient :

1. un identifiant stable ;
2. les sources et faits observés ;
3. le type : cadrage, documentation, OpenSpec, change, implémentation ou
   incertitude ;
4. la priorité : bloquante, importante ou mineure ;
5. le niveau de confiance : établi, probable ou à trancher ;
6. l’impact et les dépendances ;
7. la décision attendue du développeur ;
8. la prochaine action recommandée : absence d’action, lot de correction,
   `EDP`, `ACSM`, `RSM`, `SCM` ou `CISM`.

Proposer uniquement les modifications documentaires et OpenSpec minimales qui
relèvent de la cohérence globale. Regrouper les propositions en lots atomiques,
avec fichiers concernés, résultat attendu, comportement préservé, validations,
risques, ordre d’exécution et condition d’archivage éventuel.

Ne pas proposer de refactoring ou de réorganisation simplement pour appliquer
un modèle générique. Ne pas proposer la création initiale ni la complétion
des cadrages `PROJECT.md`, `TECHNICAL.md` et `BUILD.md` dans un lot `CGP` :
orienter ces besoins vers `EDP`. Les corrections de ces cadrages restent
possibles lorsqu’une divergence entre sources établies est démontrée et que
le lot correspondant a été validé.

## 5. Phase ATTENTE_VALIDATION — décision du développeur

Restituer le rapport d’analyse avant toute écriture. Pour chaque lot proposé,
indiquer le problème, les fichiers, la modification minimale, les validations,
les risques et les dépendances. Attendre une validation explicite du
développeur pour chaque lot logique.

Une validation ne couvre que le lot décrit. Elle n’autorise ni extension
fonctionnelle, ni modification de code, ni effet externe, ni création,
suppression, déplacement ou archivage supplémentaire. Sans validation, rester
à `ATTENTE_VALIDATION`.

## 6. Phase CORRECTION — lots approuvés

Pour chaque lot explicitement approuvé :

1. relire les seuls fichiers concernés et les règles applicables ;
2. appliquer la modification minimale autorisée aux cadrages, à la
   documentation ou aux artefacts OpenSpec ;
3. préserver UTF-8, les fins de ligne LF, les en-têtes, les conventions et les
   comportements hors périmètre ;
4. examiner les fichiers réellement touchés, vérifier l’absence de secret et
   exécuter les validations autorisées ;
5. mettre à jour le registre avec les preuves, le résultat et les écarts.

Toute incohérence nouvelle, erreur, dépendance imprévue ou demande de code
suspend le lot et ramène à `ATTENTE_VALIDATION` ou à `BLOQUÉ` selon la
décision nécessaire. Ne pas réécrire l’historique, supprimer largement ni
écraser une modification concurrente.

## 7. Phase ARCHIVAGE — uniquement si éligible

Un archivage OpenSpec est un lot distinct, explicitement validé. Il est permis
seulement si le change concerné est finalisé, que ses critères, tâches et
validations applicables possèdent des preuves observées, et qu’aucun blocage ne
subsiste. Un change archivé n’est jamais rouvert ni régularisé sur la seule
base de tâches historiques non cochées.

Si l’archivage révèle un besoin d’implémentation ou une incohérence de
spécification, ne pas l’effectuer : orienter vers le prompt adapté et signaler
la décision requise.

### Statistiques après archivage autorisé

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

## 8. Phase CONTRÔLE_FINAL et terminaison

Après les seuls lots approuvés et les archivages éligibles, refaire une lecture
ciblée des éléments touchés et de leurs relations directes. Vérifier :

* la cohérence entre cadrages, OpenSpec, documentation et état observé ;
* les fichiers réellement modifiés et l’absence de modification hors lot ;
* UTF-8, LF, validations prévues et résultats réellement observés ;
* les divergences résolues, acceptées ou restant en attente.

Restituer le registre final, les lots réalisés, fichiers touchés, validations,
archivages, décisions du développeur, écarts restants et prompts à lancer pour
les divergences non traitées. La session n’est `TERMINÉ` que lorsque ces
éléments sont prouvés.

---
Version : <VERSION>
