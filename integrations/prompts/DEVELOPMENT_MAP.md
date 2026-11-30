# DEVELOPMENT_MAP.md - Pixs PROMPTS

## Retrait des consignes de nettoyage des sessions — 13 novembre 2026

`remove-session-and-cab-cleanup-instructions` — **ARCHIVÉ, code non attribué**.
Prompts et cadrages mis à jour pour retirer les consignes de nettoyage des
sessions natives Codex/OpenCode et des données gérées par CAB, en conservant
les consignes de suppression des rapports `BLOCKER(S).md`. Validation OpenSpec
stricte réussie. Livraison prompts 1.0.23 vérifiée : commit `fdeb34a`, tag
`v1.0.23`, branches Forgejo et GitHub alignées ; activation consommateur non
attestée.
[Proposition](openspec/changes/archive/2026-11-13-remove-session-and-cab-cleanup-instructions/proposal.md),
[tâches](openspec/changes/archive/2026-11-13-remove-session-and-cab-cleanup-instructions/tasks.md).

## CAB obligatoire dans les sept prompts — 11 novembre 2026

[require-cab-for-coding-sessions](openspec/changes/archive/2026-11-11-require-cab-for-coding-sessions/),
code non attribué : ARCHIVÉ, corpus et versions propres qualifiés. CAB direct
ou piloté autonome selon le prompt ; livraison1.0.20 à constater séparément.
Aucune modification de runtime CAB ni propagation vers les consommateurs.

Coordination autonome : `enable-coder-owned-session-coordination`, code non attribué,
ARCHIVÉ, contrat commun et prompts pilotés alignés pour CAB2.7.0 ;
qualification documentaire vérifiée, livraison à constater séparément.

## Suppression des limites temporelles de revue — 11 novembre 2026

`remove-review-session-time-limits` — **code non attribué — ARCHIVÉ** :
RSMP, RCAMP et TECHNICAL.md alignés avec la spécification existante ;
contrôles documentaires et validation OpenSpec stricte réussis ; livraison à vérifier.
[Change](openspec/changes/archive/2026-11-11-remove-review-session-time-limits/proposal.md). Attribution ultérieure par ACL.

## Suppression des limites temporelles — 11 novembre 2026

`remove-coding-session-time-limits` — **code non attribué — ARCHIVÉ** :
correction de CISMP, SCMP, ISMP et de l’index selon la spécification canonique ;
contrôles documentaires et validation OpenSpec stricte réussis ; livraison à vérifier.
[Change](openspec/changes/archive/2026-11-11-remove-coding-session-time-limits/proposal.md). Attribution ultérieure par ACL.

## Intégralité du commit CI/CD — 10 novembre 2026

`clarify-cicd-complete-file-inclusion` — **code non attribué — ARCHIVÉ**.
Sept prompts, documentation et contrat Git : inclure les nouveaux fichiers non
ignorés avec les modifications suivies ; interdire les exclusions ajoutées.
Réalisation documentaire, archivage et rapport statistique individuel vérifiés.
Livraison 1.0.17 à vérifier séparément. Attribution et normalisation définitive par ACL ultérieure.
[Proposition](openspec/changes/archive/2026-11-10-clarify-cicd-complete-file-inclusion/proposal.md), [tâches](openspec/changes/archive/2026-11-10-clarify-cicd-complete-file-inclusion/tasks.md).


## Audit ciblé ACSM — 9 novembre 2026

[audit-acsm-batch-metadata](openspec/changes/archive/2026-11-09-audit-acsm-batch-metadata/proposal.md),
**code non attribué — ARCHIVÉ** : ACSM/ACSMP ajoutent l’examen en lecture seule
des codes de lot et sous-lots du change ciblé ; aucune correction, normalisation
ou réouverture d’archive. Réalisation, validations et archivage vérifiés ;
livraison CI/CD à vérifier séparément ; activation non attestée.
[Tâches](openspec/changes/archive/2026-11-09-audit-acsm-batch-metadata/tasks.md).

```mermaid
flowchart LR
  ACSM_AUDIT["audit-acsm-batch-metadata — code non attribué — ARCHIVÉ"]:::provisoire
  classDef provisoire fill:#eee,stroke:#777,stroke-dasharray:5 5
```

Raccordement commun du 9 novembre 2026 : `unify-session-coordination-contract`, ARCHIVÉ,
code non attribué ; réalisation source et validations propres au projet prompts
vérifiées, rapport individuel vérifié ; livraison distincte à constater. [Tâches](openspec/changes/archive/2026-11-09-unify-session-coordination-contract/tasks.md).

## Méthode de décision — 9 novembre 2026

[apply-coding-change-decision-method](openspec/changes/archive/2026-11-09-apply-coding-change-decision-method/proposal.md),
**code non attribué — ARCHIVÉ** : fiche par candidat, prérequis actuels séparés
de la finalisation, contrat utilisable et autorité du parent ACSP.
Réalisation documentaire, onze versions et validation finale vérifiées ; archivage réussi.
Canon : quatre exigences ajoutées, une modifiée et dix-huit préservées.
Rapport SGS individuel vérifié ; DELTA global refusé pour registre incompatible.
Suivi direct indisponible : freeze/finalize non vérifiables ; aucun nettoyage forcé.
Livraison à vérifier séparément.
Preuves : [revue](openspec/changes/archive/2026-11-09-apply-coding-change-decision-method/VALIDATION.md).
Aucune dépendance d'exécution envers les deux changes actifs préexistants.
Livraison cible 1.0.13 à constater séparément ; aucune propagation consommateur.
Attribution et normalisation définitive ultérieures par ACL.

```mermaid
flowchart LR
  DEC_METHOD["apply-coding-change-decision-method — code non attribué — ARCHIVÉ"]:::provisoire
  classDef provisoire fill:#eee,stroke:#777,stroke-dasharray:5 5
```

## Cadrage ACSP — clôture documentaire du 9 novembre 2026

[verify-acsp-coder-bootstrap](openspec/changes/archive/2026-11-09-verify-acsp-coder-bootstrap/proposal.md),
**code non attribué — ARCHIVÉ** : CISMP 0.8 et ISMP 0.7 imposent résolution
ACSP via DEVOPS.md, transmission intégrale et chargement vérifié avant tout
premier mandat métier de la session codeur. ACSP et les prompts directs sont
inchangés. Onze scénarios revus, deux blocs identiques avant JOB, versions et
UTF-8/LF vérifiés ; OpenSpec strict 9/9 avant archivage. Quatre exigences
ajoutées, quinze préexistantes conservées à l'identique. Rapport SGS individuel
vérifié ; delta global refusé pour registre incompatible, couple préservé,
SGS manuel à mandater. Livraison 1.0.12 à vérifier séparément ; aucune exécution
réelle de session pilotée ni chargement passé/futur n'est déduit de la revue.
Sources : [validation](openspec/changes/archive/2026-11-09-verify-acsp-coder-bootstrap/VALIDATION.md),
[statistiques](openspec/changes/archive/2026-11-09-verify-acsp-coder-bootstrap/STATISTICS.md).
Aucune dépendance d'exécution envers les deux autres changes actifs conservés.
Attribution ultérieure par ACL.

```mermaid
flowchart LR
  ACSP_BOOT["verify-acsp-coder-bootstrap — code non attribué — ARCHIVÉ"]:::provisoire
  classDef provisoire fill:#eee,stroke:#777,stroke-dasharray:5 5
```

## Nécessité des dépendances — clôture documentaire du 9 novembre 2026

[classify-coding-dependency-necessity](openspec/changes/archive/2026-11-09-classify-coding-dependency-necessity/proposal.md),
**code non attribué — ARCHIVÉ** : CISM/CISMP 0.7, ISM/ISMP 0.6 et ACSP 0.6
réalisent la classification sourcée par opération/phase. Préparation 1.0.10
conservée ; réalisation 1.0.11 validée documentairement et archivée.
SCM/SCMP inchangés. Revue des quinze scénarios, versions et parité vérifiées ;
OpenSpec strict 9/9 avant archivage. Six exigences ajoutées au canon, neuf
préexistantes conservées à l'identique. Rapport SGS individuel vérifié ; delta
global refusé pour registre incompatible, données préservées, SGS manuel requis.
Livraison 1.0.11 à vérifier séparément ; aucun comportement de future session
LLM ni déploiement consommateur n'est déduit de ces contrôles.
Sources : [conception](openspec/changes/archive/2026-11-09-classify-coding-dependency-necessity/design.md),
[tâches](openspec/changes/archive/2026-11-09-classify-coding-dependency-necessity/tasks.md),
[contrôles](openspec/changes/archive/2026-11-09-classify-coding-dependency-necessity/VALIDATION.md),
[statistiques](openspec/changes/archive/2026-11-09-classify-coding-dependency-necessity/STATISTICS.md).
Le contrat de coordination fournit la base documentaire ; aucune dépendance
d'exécution envers les deux changes actifs conservés. Attribution ultérieure par ACL.

```mermaid
flowchart LR
  DEP_NEC["classify-coding-dependency-necessity — code non attribué — ARCHIVÉ"]:::provisoire
  classDef provisoire fill:#eee,stroke:#777,stroke-dasharray:5 5
```

## Portée des dépendances — 9 novembre 2026

[scope-dependency-blocking-to-required-work](openspec/changes/archive/2026-11-09-scope-dependency-blocking-to-required-work/proposal.md),
code non attribué : ARCHIVÉ le 9 novembre 2026 ; règles par phase et
développement local sur contrat validé, qualification documentaire réussie. Aucune dépendance
opérationnelle vers les changes préexistants : leurs contrats sont des sources
de lecture et leurs tâches restent inchangées. OpenSpec strict 9/9, onze versions et parité vérifiées ; rapport SGS individuel
vérifié. Delta global refusé pour registre incompatible, couple préservé ;
SGS manuel à mandater. Livraison 1.0.9 autorisée après validation de l'inventaire complet ;
résultat de publication à vérifier séparément.
Attribution ultérieure par ACL.

```mermaid
flowchart LR
  DEP_SCOPE["scope-dependency-blocking-to-required-work — code non attribué — ARCHIVÉ"]:::provisoire
  classDef provisoire fill:#eee,stroke:#777,stroke-dasharray:5 5
```

## Revue de fond ACL — 9 novembre 2026

[complete-acl-substantive-review](openspec/changes/archive/2026-11-09-complete-acl-substantive-review/proposal.md), code non attribué : archivé ; contrat et contrôles documentaires vérifiés, qualification en projet consommateur et livraison non démontrées. Attribution ultérieure par ACL.

```mermaid
flowchart LR
  ACLREV["complete-acl-substantive-review — code non attribué — ARCHIVÉ"]:::provisoire
  classDef provisoire fill:#eee,stroke:#777,stroke-dasharray:5 5
```

## Dépendances SCM — 9 novembre 2026

[complete-scm-dependencies](openspec/changes/archive/2026-11-09-complete-scm-dependencies/proposal.md), code non attribué : archivé le 9 novembre 2026 ; traitement des dépendances SCM/SCMP validé documentairement, livraison non encore vérifiée. Attribution ultérieure par ACL.

```mermaid
flowchart LR
  SCMDEP["complete-scm-dependencies — code non attribué — ARCHIVÉ"]:::provisoire
  classDef provisoire fill:#eee,stroke:#777,stroke-dasharray:5 5
```

## Coordination des dépendances — 9 novembre 2026

[coordinate-coding-session-dependencies](openspec/changes/archive/2026-11-09-coordinate-coding-session-dependencies/proposal.md), code non attribué : archivé le 9 novembre 2026 ; choix pause ou arrêt ajouté aux six prompts de codage et validé par contrôles documentaires et OpenSpec strict. Notifications suivies séparément dans CAB ; aucune qualification en session réelle ni livraison ne sont démontrées à ce stade. Attribution ultérieure par ACL.

```mermaid
flowchart LR
  COORD["coordinate-coding-session-dependencies — code non attribué — ARCHIVÉ"]:::provisoire
  classDef provisoire fill:#eee,stroke:#777,stroke-dasharray: 5 5
```

## Visibilité des sessions directes — SCM 1.0.4

[register-direct-coding-sessions](openspec/changes/archive/2026-11-08-register-direct-coding-sessions/), code non attribué : archivé ; publication distincte à vérifier.

## Contrats SGS et suivi de session — SCM 1.0.3

[align-sgs-session-contracts](openspec/changes/archive/2026-11-06-align-sgs-session-contracts/), code non attribué : ARCHIVÉ — CLOS.
Isolation CHANGE/global, preuves stdin, ressources REPORT bornées, rapports
historiques, agents libres, suivi à l’amorçage et nettoyage statistique ciblé.
Qualification et archivage normaux réussis ; rapport individuel vérifié.
Delta global refusé pour contrat incompatible, couple préservé, sans blocage
de clôture. Livraison viaDIU prévue par SCM ; résultat distant vérifié à son
issue, sans activation. Voir QUALIFICATION.md du change.
Attribution définitive et convergence des sous-lots par ACL ultérieure.

```mermaid
flowchart LR
  sgsFixes["align-sgs-session-contracts<br/>code non attribué — ARCHIVÉ / CLOS"]
  classDef provisional fill:#fff3cd,stroke:#9a6700,stroke-dasharray:5 5
  class sgsFixes provisional
```


Delta SCM du 5 novembre 2026 : [nonblocking-global-statistics-maintenance](openspec/changes/archive/2026-11-05-nonblocking-global-statistics-maintenance/proposal.md), archivé, **code non attribué** ; douze prompts et contrat SGS vérifiés ; OpenSpec strict réussi ; CI/CD non demandée. Attribution ultérieure par ACL.

```mermaid
flowchart LR
  SGS_NB["nonblocking-global-statistics-maintenance — code non attribué — ARCHIVÉ"]:::provisoire
  classDef provisoire fill:#eee,stroke:#777,stroke-dasharray: 5 5
```

Delta SCM du 5 novembre 2026 : [clarify-scm-delivery-preconditions](openspec/changes/archive/2026-11-05-clarify-scm-delivery-preconditions/proposal.md), archivé, **code non attribué** ; préconditions et inventaire validés en contrôles documentaires et OpenSpec strict ; CI/CD non demandée. Le relevé ACL historique ci-dessous reste daté. Attribution ultérieure par ACL.

```mermaid
flowchart LR
  PREVOL["clarify-scm-delivery-preconditions — code non attribué — ARCHIVÉ"]:::provisoire
  classDef provisoire fill:#eee,stroke:#777,stroke-dasharray: 5 5
```

## 1. Périmètre et fraîcheur

Relevé documentaire du **28 octobre 2026**, plan **ACL-PROMPTS-R1** validé
explicitement par le développeur. Couverture : **9 changes**, dont **1 actif
et 8 archivés**, recensés dans le [registre des codes](openspec/BATCH_CODES.md).

Sources : [PROJECT.md](PROJECT.md), [TECHNICAL.md](TECHNICAL.md),
[BUILD.md](BUILD.md), [DEVOPS.md](DEVOPS.md), propositions, conceptions,
tâches et spécifications des neuf changes. Les sources individuelles sont
liées dans les tableaux ci-dessous. La convention et les attributions sont
celles du registre ; les identifiants et dossiers OpenSpec restent inchangés.

Les codes des huit archives sont des **attributions rétrospectives du
28 octobre 2026, plan ACL-PROMPTS-R1 validé**. Ils ne sont pas leurs codes
d’origine. Aucune archive n’est rouverte ou revalidée par cette annotation.

Les validations OpenSpec globales standard et stricte ont réussi le
28 octobre 2026 : 3 éléments réussis, 0 échoué, sans avertissement chacune.
Ces contrôles portent sur les éléments actifs et canoniques reconnus par
OpenSpec ; les annotations des archives et les liens sont contrôlés séparément.
Les ratios de tâches sont constatés dans les fichiers liés, sans nouvelle
qualification de leurs preuves historiques. Aucune livraison, activation,
publication distante ou disponibilité d’un service n’est attestée ici.

Amendement ciblé du **4 novembre 2026** pour GIT08 : la spécification
[coding-session-git](openspec/specs/coding-session-git/spec.md) et le
[delta actif](openspec/changes/independent-coding-session-git-publications/specs/coding-session-git/spec.md)
prévoient désormais le commit et la livraison CI/CD inclus dans SCM/SCMP,
via DIU en root avec version incrémentée. Les autres prompts conservent le
commit sur demande explicite distincte. Cet alignement documentaire ne prouve
aucune exécution, livraison ni revalidation des travaux historiques ; les
ratios et états historiques ci-dessus sont conservés.

## 2. Vue d’ensemble

Convention : **A → B signifie que A dépend de B**.
Aucune flèche entre changes n’est dessinée : aucune dépendance explicite
inter-change n’a été identifiée dans les artefacts examinés. Cela ne prouve
pas une indépendance absolue.

```mermaid
flowchart TB
  subgraph MODELES["Politique des modèles"]
    PLLM01["PLLM01 · Fraîcheur initiale PLLM<br/>Archivé · 6/6 tâches cochées"]
  end

  subgraph GIT["Cycle Git des sessions"]
    subgraph TRANSVERSE["Règles transverses"]
      GIT01["GIT01 · Commit et publications<br/>Archivé · 7/7"]
      GIT07["GIT07 · Remplacement distant<br/>Archivé · 4/4"]
      GIT08["GIT08 · Publications indépendantes<br/>Actif · 6/6"]
    end

    subgraph LOCAL["Préparation du commit local"]
      GIT05["GIT05 · Commit et tag locaux<br/>Archivé · 4/4"]
      GIT06["GIT06 · Exclusion des fichiers ignorés<br/>Archivé · 4/4"]
    end

    subgraph DISTANT["Publications distantes"]
      GIT02["GIT02 · Forgejo<br/>Archivé · 4/4"]
      GIT03["GIT03 · GitHub<br/>Archivé · 4/4"]
      GIT04["GIT04 · GitLab<br/>Archivé · 4/4"]
    end
  end

  classDef archive fill:#edf2f7,stroke:#64748b,color:#172033;
  classDef actif fill:#fff4cc,stroke:#a16207,stroke-width:3px,color:#172033;
  class PLLM01,GIT01,GIT02,GIT03,GIT04,GIT05,GIT06,GIT07 archive;
  class GIT08 actif;
```

## 3. Regroupements et lecture détaillée

Les propositions et conceptions justifient deux domaines : politique des
modèles pour PLLM01, cycle Git des sessions pour GIT01 à GIT08.
Dans ce dernier, GIT05 et GIT06 concernent la préparation locale ; GIT02,
GIT03 et GIT04 les destinations distantes ; GIT01, GIT07 et GIT08 les règles
transverses. Les encadrés expriment une appartenance, pas une dépendance.
Le volume de neuf lots permet une vue unique ; aucun lot n’est omis.
Les sous-ensembles Git ne sont pas de nouvelles familles de codes.

## 4. Registre des lots et avancement

Les liens des propositions et conceptions justifient le domaine ; les fichiers
de tâches permettent de revérifier les ratios. Les titres complets et les preuves
d’attribution figurent dans le registre des codes.

| Code | Change | État | Tâches cochées | Réalisabilité des travaux restants | Sources |
|---|---|---|---|---|---|
| PLLM01 | `limit-pllm-freshness-to-session-start` | Archivé | 6/6 | Sans objet : archive close | [proposition](openspec/changes/archive/2026-10-26-limit-pllm-freshness-to-session-start/proposal.md), [conception](openspec/changes/archive/2026-10-26-limit-pllm-freshness-to-session-start/design.md), [tâches](openspec/changes/archive/2026-10-26-limit-pllm-freshness-to-session-start/tasks.md) |
| GIT01 | `align-coding-session-git-publication` | Archivé | 7/7 | Sans objet : archive close | [proposition](openspec/changes/archive/2026-10-27-align-coding-session-git-publication/proposal.md), [conception](openspec/changes/archive/2026-10-27-align-coding-session-git-publication/design.md), [tâches](openspec/changes/archive/2026-10-27-align-coding-session-git-publication/tasks.md) |
| GIT02 | `align-forgejo-lease-and-tag-push` | Archivé | 4/4 | Sans objet : archive close | [proposition](openspec/changes/archive/2026-10-27-align-forgejo-lease-and-tag-push/proposal.md), [conception](openspec/changes/archive/2026-10-27-align-forgejo-lease-and-tag-push/design.md), [tâches](openspec/changes/archive/2026-10-27-align-forgejo-lease-and-tag-push/tasks.md) |
| GIT03 | `align-github-lease-and-tag-push` | Archivé | 4/4 | Sans objet : archive close | [proposition](openspec/changes/archive/2026-10-27-align-github-lease-and-tag-push/proposal.md), [conception](openspec/changes/archive/2026-10-27-align-github-lease-and-tag-push/design.md), [tâches](openspec/changes/archive/2026-10-27-align-github-lease-and-tag-push/tasks.md) |
| GIT04 | `align-gitlab-normal-push-and-tag` | Archivé | 4/4 | Sans objet : archive close | [proposition](openspec/changes/archive/2026-10-27-align-gitlab-normal-push-and-tag/proposal.md), [conception](openspec/changes/archive/2026-10-27-align-gitlab-normal-push-and-tag/design.md), [tâches](openspec/changes/archive/2026-10-27-align-gitlab-normal-push-and-tag/tasks.md) |
| GIT05 | `align-local-git-commit-and-tag` | Archivé | 4/4 | Sans objet : archive close | [proposition](openspec/changes/archive/2026-10-27-align-local-git-commit-and-tag/proposal.md), [conception](openspec/changes/archive/2026-10-27-align-local-git-commit-and-tag/design.md), [tâches](openspec/changes/archive/2026-10-27-align-local-git-commit-and-tag/tasks.md) |
| GIT06 | `exclude-tracked-ignored-files` | Archivé | 4/4 | Sans objet : archive close | [proposition](openspec/changes/archive/2026-10-27-exclude-tracked-ignored-files/proposal.md), [conception](openspec/changes/archive/2026-10-27-exclude-tracked-ignored-files/design.md), [tâches](openspec/changes/archive/2026-10-27-exclude-tracked-ignored-files/tasks.md) |
| GIT07 | `force-replace-coding-remotes` | Archivé | 4/4 | Sans objet : archive close | [proposition](openspec/changes/archive/2026-10-27-force-replace-coding-remotes/proposal.md), [conception](openspec/changes/archive/2026-10-27-force-replace-coding-remotes/design.md), [tâches](openspec/changes/archive/2026-10-27-force-replace-coding-remotes/tasks.md) |
| GIT08 | `independent-coding-session-git-publications` | Actif | 6/6 | À VÉRIFIER : finalisation complète | [proposition](openspec/changes/independent-coding-session-git-publications/proposal.md), [conception](openspec/changes/independent-coding-session-git-publications/design.md), [tâches](openspec/changes/independent-coding-session-git-publications/tasks.md) |

Totaux documentaires : **37/37** tâches cochées dans les huit archives,
**6/6** dans le change actif, soit **43/43** au total.
Un ratio de tâches ne mesure pas un pourcentage de réalisation fonctionnelle.
Un change archivé reste clos, même si ses anciennes règles ont été remplacées
par une évolution ultérieure ; l’historique n’est pas réécrit.

## 5. Registre des dépendances

| Relation examinée | Nature et phase | Condition ou constat | État et preuve |
|---|---|---|---|
| Dépendances directes entre les neuf changes | Développement inter-change | Aucune relation explicitement attestée dans les propositions et conceptions liées en section 4 | Non établies ; ne pas assimiler à une absence certaine |
| Dépendances réciproques ou cycles | Développement inter-change | Aucun cycle attesté dans les mêmes artefacts | Non établis ; à réexaminer si de nouvelles relations sont documentées |
| Commit et tag locaux avant publication distante de GIT08 | Prérequis d’exécution, phase de publication | Commit et tag locaux vérifiés avant les publications dépendantes | Disponibilité réelle NON VÉRIFIÉE ; règle documentée dans la [conception GIT08](openspec/changes/independent-coding-session-git-publications/design.md) |
| Forgejo, puis GitHub, puis GitLab | Ordre d’exécution des publications de GIT08 | Tenter les destinations configurées avec le même SHA ; l’échec d’une destination ne bloque pas les suivantes | Règle documentée dans la même conception ; aucune dépendance de développement entre GIT02, GIT03 et GIT04 déduite |

L’historique des changements de politique Git n’est pas une preuve de
dépendance actuelle entre changes. Aucun prérequis externe de développement
n’est attesté comme manquant ; aucune vérification réseau ou runtime n’a été
effectuée. Les éventuels prérequis non documentés restent inconnus.

## 6. Orientation de la progression

Un seul change actif est recensé : **GIT08**. Il porte 6/6 tâches cochées et
une validation OpenSpec réussie. Sa réalisabilité pour une finalisation
complète reste **À VÉRIFIER** : les coches et la validation structurelle ne
démontrent pas tous les critères de clôture, livraison ou publication.

Orientation : examiner les preuves de finalisation de ce change existant
avant de proposer un nouveau change. Revérifier les tâches, critères,
preuves et prérequis requis par le prompt de session retenu.
Aucune dépendance de développement manquante n’est attestée pour GIT08 ;
cela ne vaut ni disponibilité runtime ni autorisation d’archivage.
Aucun classement concurrent n’est nécessaire : il n’existe pas de second
candidat actif. L’effort et l’effet de déblocage ne sont pas quantifiés.

Pour toute sélection ultérieure, respecter d’abord la cible, les priorités,
le périmètre autorisé et les réservations. Pondérer ensuite la réalisabilité,
le nombre et la difficulté des dépendances non satisfaites, l’effet de
déblocage direct puis transitif, une unité validable, l’effort et l’incertitude
documentés. Ne masquer aucun blocage et produire tout BLOCKERS.md requis.
Cette orientation ne lance aucune session, ne crée aucun change et
n’autorise aucun archivage.

## 7. Incertitudes et contrôles

Aucun code ambigu, collision ou change sans code n’est recensé dans le
périmètre couvert. Les neuf correspondances sont attestées par les titres
des propositions ; aucune réservation supplémentaire n’a été identifiée.

Les dépendances non attestées, l’effort de finalisation et les critères
restants de GIT08 demeurent à vérifier par la session éventuellement mandatée.
La cartographie est une synthèse datée ; les spécifications et preuves
applicables prévalent en cas de divergence. L’absence d’entrée ou de flèche
ne prouve ni réalisation ni disponibilité d’un prérequis.

Le rendu graphique a été vérifié le 28 octobre 2026 avec Mermaid 11.4.1
dans Chromium headless, sans installation de dépendance dans le projet.
Le titre du groupe des modèles a été raccourci pour éviter son chevauchement
avec le nœud PLLM01. Les neuf nœuds, leurs regroupements, les codes, les
dépendances et les données d’avancement sont conservés. Les tableaux restent
accessibles sans rendu graphique. Preuves : [rendu PNG](reports/mermaid-check/development-map.png)
et [rendu SVG](reports/mermaid-check/development-map.svg), artefacts non versionnés.

## 8. Légende

- Encadré : domaine ou sous-domaine documenté, sans dépendance implicite.
- Gris et libellé « Archivé » : change archivé, sans revalidation historique.
- Jaune à bord renforcé et libellé « Actif » : change encore actif.
- `n/m` : tâches cochées sur tâches recensées, sans équivalence avec une qualification fonctionnelle.
- `A → B` : **A dépend de B**, uniquement sur relation justifiée.
- Aucune flèche : aucune dépendance représentée, sans garantie d’indépendance absolue.
- `À VÉRIFIER` : informations insuffisantes pour conclure à la réalisabilité de la phase considérée.
- `NON VÉRIFIÉE` : disponibilité réelle du prérequis non contrôlée ; distincte d’une règle documentée.
- Codes des archives : annotations rétrospectives datées, sans changement d’identité ni réouverture.

## Unités développables CISM/CISMP — 9 novembre 2026

[prioritize-developable-coding-units](openspec/changes/archive/2026-11-09-prioritize-developable-coding-units/proposal.md), code non attribué : archivé ; sélection, autonomie interne et coordination sur réservations effectives vérifiées documentairement. Qualification en session consommatrice et activation de la boîte CAB non revendiquées. Publication DIU 1.0.8 distincte de la qualification documentaire.

## Consolidation ACSP — 11 novembre 2026

[consolidate-piloted-rules-in-acsp](openspec/changes/archive/2026-11-11-consolidate-piloted-rules-in-acsp/proposal.md),
code non attribué : ARCHIVÉ, 18 contrôles documentaires et OpenSpec strict 10/10 avant archivage. ACSP devient la source explicitement résolue des
clauses codeur déplacées depuis la copie template ; autonomie CAB préservée.
Contrôles documentaires sans prérequis produit externe ; livraison à vérifier.
La suppression de la copie template relève du change consommateur distinct.

[delegate-sgs-to-cab](openspec/changes/archive/2026-11-13-delegate-sgs-to-cab/), code non attribué : migration SGS vers CAB3.1.0, livraison prompts1.0.22 en cours.
