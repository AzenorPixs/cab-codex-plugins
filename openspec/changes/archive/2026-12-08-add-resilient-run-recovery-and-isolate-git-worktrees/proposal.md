# Reprise des RUNs et isolation des worktrees Git

Code de lot non attribué.

## Why

Le parcours d’un RUN peut rester bloqué malgré un effet Git déjà vérifié ou une commande dont l’absence de lancement est prouvée. Un index de session isolé protège son contenu, tandis que des RUNs travaillant dans la même arborescence peuvent encore se gêner. La reprise doit rester accessible depuis le protocole CAB avec les preuves, les mandats et les reçus d’origine.

Les cas du 8 décembre 2026 incluent l’opération TED 1937, l’expiration du bail du journal après la livraison 401, l’attente de publication d’un second RUN direct et le conflit avant commit de la livraison 402, dont l’index omettait les fichiers de l’archive.

## What Changes

- **Lot 1 — Reprise sur preuves.** Exposer l’inspection, l’aperçu, l’application et le suivi des reprises dans CAB et MCP. Couvrir les refus certains avant lancement, le rattachement des publications directes parallèles et les baux expirés après un effet confirmé.
- **Lot 2 — Isolation et réconciliation Git.** Fournir un worktree par change sous GIT ou CICD. Tracer les déplacements d’archive, réconcilier la branche privée avec la cible avant publication, qualifier l’arbre candidat et reprendre les envois par forge sur le même reçu.

Le passage en **4.0.0** est la cible de livraison validée pour ce changement. Les plans et les reçus restent agnostiques du projet, du change, du RUN et de l’agent. Les RUNs existants restent reprenables selon leur profil et leurs preuves.

## Impact

- Capacités `system-platform` et `git-delivery-recovery`, protocole et outils CAB/MCP de reprise.
- Rattachement natif, stockage du worktree, réservations, archivage OpenSpec, Git et construction des artefacts du change.
- Qualification de bout en bout avec PostgreSQL, workers CAB, Git et deux forges de test.
