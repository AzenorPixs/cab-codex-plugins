# Validation SCM — Fraîcheur PLLM au démarrage initial

Date du compte rendu : 26 octobre 2026. Session directe SCM, projet Pixs PROMPTS.

## Périmètre et décisions

Le développeur a validé la proposition des onze prompts, puis l'harmonisation
documentaire et un unique cycle OpenSpec avec archivage et statistiques.
Ses précisions imposent deux référentiels uniques : prompts pour les prompts,
template pour ancien protocole local. Les copies consommatrices ne font pas
autorité ; leur remplacement depuis leurs sources relève d’une synchronisation distincte.
Aucune copie n'est corrigée et aucune synchronisation externe n'est exécutée ici.

## Contrôles exécutés

| Contrôle | Commande ou mécanisme exécuté | Résultat |
| --- | --- | --- |
| Résolution SCM | `python3 -B /home/ade/.codex/plugins/cache/tools-codex/prompt/0.7.11/skills/prompt/scripts/resolve_prompt.py SCM --project-root /home/devops/datas/prompts` | Référentiel DEVOPS.md, SCM.md résolu et lu intégralement par segments |
| Unité des onze prompts | Commande ponctuelle `/home/devops/python/current/bin/python3 -B -c` avec assertions sur le bloc attendu, préfixe et suffixe avant/après édition | 11/11 conformes ; contenu hors bloc inchangé |
| Contrôle documentaire global renouvelé | Commande ponctuelle Python avec assertions sur les onze blocs, les clauses initiales, la conservation, les exceptions, le repli inférieur, les prévols et les documents communs | Réussi après les précisions du développeur |
| Périmètre | Comparaison SHA-256 des documents Markdown racine avec les empreintes avant écriture | 14 documents attendus dans prompts et 2 dans template ; autres documents racine inchangés, hors les deux DEVOPS.md régénérés extérieurement et conservés |
| Copies du protocole | Empreinte avant/après de prompts/ancien protocole local | Identique ; seule la source template a été modifiée |
| Encodage | Décodage UTF-8 strict, absence de BOM et de CR, LF finale sur les fichiers concernés | Réussi |
| Source template | Retrait en mémoire de la seule section PLLM ajoutée puis comparaison SHA-256 au contenu initial | Empreinte identique : reste du protocole préservé |
| OpenSpec ciblé | `/home/devops/.local/npm/bin/openspec validate limit-pllm-freshness-to-session-start --strict` | Réussi |
| OpenSpec global standard | `/home/devops/.local/npm/bin/openspec validate --all` | 1 réussi, 0 échoué |
| OpenSpec global strict | `/home/devops/.local/npm/bin/openspec validate --all --strict` | 1 réussi, 0 échoué |

Un premier contrôle ciblé strict a signalé une exigence de plus de 500
caractères. Elle a été découpée en deux exigences ; les validations ci-dessus
ont ensuite réussi. Aucun diagnostic n'a été masqué.

Le contrôle final a détecté une régénération extérieure des deux DEVOPS.md,
portant les relevés d’environnement du 26 octobre à 16:50:55Z et 16:50:56Z. L'agent ne
les a pas écrits. Leur contenu utile a été relu ; chemins des prompts, Python
et OpenSpec inchangés. Les nouveaux contenus sont conservés et leurs
empreintes vérifiées séparément, sans les attribuer à cette réalisation.

## Revue des critères

Le démarrage initial conserve la sélection Valide récente et le seuil strict
de 28 800 secondes ; rapport absent, futur, inexploitable ou trop ancien à ce
démarrage entraîne l'évaluation existante. Tâches, changements de change dans
le cycle, sous-jobs, pauses, reprises et compactages ne relancent pas cette
fraîcheur et conservent le choix. Seuls panne réelle et instruction explicite
permettent réévaluation ou repli en cours de session. Le repli automatique
après panne est inférieur dans l'ordre du skill. Réconciliation, prévols requis
et attente sans réessai en l'absence de politique admissible sont conservés.

La revue est documentaire : la présence d'une règle ne prouve pas son
application par une session déjà active ou par un outil externe.

## Matrice documentaire SCM

| Document | État et preuve |
| --- | --- |
| Projet réel | Référentiels observés dans DEVOPS.md et précisés par le développeur ; onze prompts sources et source template modifiés |
| prompts/AGENTS.md et template/AGENTS.md | Inchangés : règles générales et ordre de priorité compatibles ; empreintes conservées |
| prompts/PROJECT.md | Inchangé : sections Objet et Organisation déjà consacrées au référentiel commun ; aucune synchronisation externe n’est exécutée |
| template/PROJECT.md | Inchangé : document réduit à son titre ; aucun cadrage nouveau hors objectif |
| prompts/TECHNICAL.md | Mis à jour : Format et organisation, Modes d'exécution et clauses PLLM alignées sur les deux sources |
| template/TECHNICAL.md | Inchangé : titre seul, sans clause PLLM contradictoire ; le protocole porte la règle |
| BUILD.md des deux projets | Inchangés : aucun changement de construction, packaging ou déploiement ; prompts/BUILD.md prévoit les contrôles documentaires |
| DEVOPS.md des deux projets | Régénérés extérieurement, sans écriture de l'agent ; relus, résolution et outils applicables inchangés ; contenus conservés |
| README.md des deux projets | Inchangés : titres seuls ; la règle technique est portée par les documents prévus, sans nouvelle présentation publique nécessaire |
| CHANGELOG.md des deux projets | Mis à jour sous Unreleased : comportement PLLM et limite des copies ; aucune version inventée |
| prompts/INDEX.md | Mis à jour : résumé PLLM cohérent et source du protocole précisée |
| prompts/ancien protocole local | Copie sans autorité, inchangée par empreinte ; sa présence d'anciennes clauses ne qualifie pas le contrat de référence |
| template/ancien protocole local | Mis à jour : section PLLM ciblée ajoutée avant le protocole de communication ; autres sections conservées |
| prompts/openspec/specs/ | Vide avant ce change ; le delta orchestrated-pllm-session sera synchronisé par l'archivage autorisé |
| template/openspec/specs/ | Aucun fichier Markdown trouvé ; pas de second change créé, le présent change couvre l'alignement de la source template |

## Limites et clôture

Aucun code applicatif, prompt direct, service, configuration, dépendance ou
copie consommatrice n'est modifié. Aucun benchmark PLLM, prévol natif, RUN,
test CAB, Docker/LXC ou synchronisation externe n'est exécuté : non pertinents
pour la qualification documentaire demandée. Aucune compétence de télémétrie
pilotée n'est invoquée en SCM. Les métriques non mesurées seront notées N/A
dans le rapport d'archive. L'archivage et les étapes Git conditionnelles sont
vérifiés séparément après les contrôles de réalisation.
