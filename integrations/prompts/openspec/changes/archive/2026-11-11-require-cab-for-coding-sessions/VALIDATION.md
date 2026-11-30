# Validation — CAB obligatoire, livraison prompts1.0.20

## Mandat et périmètre

Le développeur a validé les sept prompts et la réalisation SCM jusqu’à CI/CD
1.0.20 avec versions propres incrémentées et autonomie des agents. Périmètre :
projet prompts uniquement, aucun runtime CAB ni copie consommatrice modifié.
SCM/SCMP/CISM/CISMP jusque-là non numérotés reçoivent leur première version
explicite1.0.20 ; ISM0.12→0.13, ISMP0.14→0.15, ACSP0.12→0.13.
La modification DEVOPS préexistante fait partie de l’inventaire validé et de
la livraison complète ; elle n’a pas été écrite par cette réalisation.

## Contrôles exécutés

| Contrôle | Résultat | Preuve |
|---|---|---|
| Sept profils, versions, rattachement, autonomie et règles Git | réussis | output/scm/cab-systematic-20261111/validation.json |
| Résolutions normales et numérotées, bornes à un change, refus des syntaxes invalides | réussis | même fichier |
| Deux projets de fixture utilisant le même référentiel | réussis | même fichier et fixtures sous output |
| Liens/ancres, UTF-8/LF et périmètre | aucune régression ni lien préexistant défectueux | même fichier |
| OpenSpec du change strict | réussi avant archivage | openspec validate require-cab-for-coding-sessions --strict --no-interactive |
| Spécifications canoniques existantes avant archivage |6/6 réussies | output/scm/cab-systematic-20261111/specs-before-archive.txt |
| CAB direct réel | RUN enregistré, moniteur2.7.2 actif, boîte durable consultable | direct-start.json, cab-capabilities.json, direct-inbox.json sous output |
| Identités et télémétrie | fenêtre gelée, identité réelle conservée ; collecteur native-source-unavailable, modèles non exposés et compteurs N/A | native-sgs.json, direct-freeze.json sous output |

Les premières vérifications ont corrigé deux fins de ligne perdues lors du
remplacement des versions en pied de fichier. CISMP sans numéro est rejeté par
le résolveur existant ; sa qualification passe par CISMP1 et1CISMP1. Ce résultat
n’est pas un défaut à corriger dans le plugin PROMPT hors périmètre.

Ces contrôles valident le corpus et la résolution, pas l’exécution de sept
sessions de codage réelles. Aucun test produit Pixs ni scénario runtime CAB
n’a été relancé. La visibilité du RUN direct est vérifiée séparément de ses
mesures natives indisponibles et de sa notification push non qualifiée.

## Matrice documentaire

| Élément | État et justification |
|---|---|
| AGENTS.md | inchangé, priorité à la demande explicite et au prompt invoqué ; aucune propagation de règles générales |
| PROJECT.md | mis à jour, règle des sept profils et périmètre du corpus |
| TECHNICAL.md | mis à jour, résolution CAB obligatoire limitée aux sept, autres processus conservés |
| BUILD.md | mis à jour, contrat distribué sans duplication du runtime |
| DEVOPS.md | inchangé par la réalisation, inventaire préexistant inclus ; outils prescrits Python/Node/OpenSpec/Git utilisés |
| DEVELOPMENT_MAP.md | amendement ciblé du change, code non attribué, aucune reconstruction globale |
| README.md | usage CAB, prévol et distinction avec les autres processus alignés |
| CHANGELOG.md | entrée1.0.20 avec comportement et versions des sept prompts |
| INDEX.md | modes, versions, autonomie et résolution des variantes alignés |
| Sept prompts | CAB obligatoire et autonomie explicites ; étapes historiques distinctes, règles Git conservées |
| SESSION_COORDINATION.md | version1.4, contrat commun centralisé, prévol/exception/reprise/clôture et profils distincts |
| OpenSpec | nouvelle capacité coding-session-cab ; adaptations ciblées de visibilité directe, pilotage et coordination |

## Livraison et limites

Le mandat comprend archivage, rapport SGS individuel, tentative DELTA sur le
seul global existant puis livraison DIU1.0.20. Les reçus observés sont conservés
sous output/scm/cab-systematic-20261111/, hors Git. Une incompatibilité du global
SGS ne déclenche aucun REBUILD. Aucun CABU, changement de runtime ou migration
de session active d’un autre projet n’est inclus dans cette livraison de corpus.
