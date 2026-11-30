# Validation — 9 novembre 2026

## Scénarios documentaires revus

| Scénario | Résultat dans le contrat |
| --- | --- |
| SCM direct, dépendance interne | L'agent déclare et réalise dans son mandat ; aucune pause induite. |
| SCMP, dépendance hors périmètre | Le parent prépare l'extension pour validation ; ACSP ne l'adopte pas seul. |
| CISM/ISM, unités épuisées | Choix pause ou arrêt explicite préservé. |
| CISMP/ISMP, résultat du codeur | Le parent valide et publie une seule fois. |
| Avis reçu et critère incomplet | Traitement distinct de la satisfaction ; pas de tâche cochée sur avis seul. |
| Pause explicite | Aucun réveil ni sondage périodique ; reprise explicitement autorisée. |
| Transport absent ou résultat inconnu | Limite visible, réconciliation selon le protocole, travaux indépendants conservés. |
| Session directe | Aucun orchestrateur ou serveur OpenCode créé par la seule coordination. |

Sept renvois et versions ont été vérifiés, ainsi que l'absence de la référence
dans le catalogue exécutable, l'absence de scripts CAB copiés dans le contrat,
UTF-8/LF et la validation OpenSpec stricte globale. Les quatre archives
préexistantes à inclure ont des tâches closes et un rapport individuel.

Les quatre couples de modes sont testés par le projet cab ; ce projet conserve
ses propres preuves. Ces contrôles ne prétendent pas faire exécuter les sept
prompts par des agents utilisateurs ni qualifier leur adoption réelle.

## Revue documentaire

| Source | État et motif |
| --- | --- |
| AGENTS.md | Inchangé : identité prompts et autorisations conservées. |
| PROJECT.md, TECHNICAL.md, BUILD.md, README.md, CHANGELOG.md | Amendés pour la référence métier et la livraison prompts 1.0.14. |
| DEVOPS.md | Modification préexistante générée par DIU, préservée et incluse sur validation. |
| INDEX.md | Référence non exécutable et séparation avec le protocole technique. |
| SCM, SCMP, CISM, CISMP, ISM, ISMP, ACSP | Renvois explicites et versions individuelles incrémentées. |
| DEVELOPMENT_MAP.md, openspec/BATCH_CODES.md | Maintenance ciblée, code non attribué. |

Le suivi SGS initial est en file d'attente ; les mesures indisponibles ne
sont pas inventées ou réparties entre les deux projets.
