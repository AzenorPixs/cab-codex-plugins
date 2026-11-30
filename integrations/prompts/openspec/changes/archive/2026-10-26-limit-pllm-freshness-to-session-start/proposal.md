# PLLM01 — Proposition — Fraîcheur PLLM au seul démarrage initial

## Why

Les onze prompts pilotés contrôlent actuellement la fraîcheur PLLM à l'entrée
ou à la reprise du RUN. Le seuil de huit heures peut ainsi provoquer une
réévaluation pendant une session dont le modèle fonctionne. Le développeur
demande de conserver le choix vérifié pendant toute cette session.

## What Changes

- Limiter le contrôle des huit heures au démarrage initial de la session.
- Conserver le choix pendant tâches, changements de change dans le cycle,
  sous-jobs, pauses, reprises et compactages.
- Réserver les réévaluations et bascules en cours de session aux pannes réelles
  du modèle et aux instructions explicites du développeur.
- En cas de panne, conserver la réévaluation immédiate et limiter la bascule
  automatique à la première politique disponible de priorité inférieure.
- Préserver prévols requis, réconciliation CAB, permissions et indisponibilité.
- Harmoniser INDEX.md, TECHNICAL.md et CHANGELOG.md dans prompts, ainsi que
  la seule source du protocole dans le projet template et son historique.

## Capabilities

### New Capabilities

- `orchestrated-pllm-session`: stabilité du choix PLLM pendant la session pilotée.

### Modified Capabilities

Aucune capacité canonique existante dans openspec/specs/.

## Impact

Dans /home/devops/datas/prompts : ACSP.md, ACSMP.md, CISMP.md, DOPP.md,
GSCMP.md, ISMP.md, PPSCP.md, RCAMP.md, RSMP.md, SCMP.md, SPCMP.md,
INDEX.md, TECHNICAL.md, CHANGELOG.md et les artefacts de ce seul change.
Dans /home/devops/datas/template : ancien protocole local et CHANGELOG.md.
Les copies consommatrices de ancien protocole local restent inchangées sur
instruction explicite du développeur. Aucune distribution ou activation.
Aucune modification de prompt direct, configuration, dépendance ou service.
