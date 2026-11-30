# GIT03 — Aligner la publication GitHub des prompts sur le flux Git de référence

## Why

Les prompts publient actuellement la branche GitHub avec `--force`. Le flux
de référence utilise un lease après récupération des références et configure le suivi
local avec `--set-upstream`, puis publie le tag annoté séparément sans
forçage. Les prompts doivent éviter d'écraser une mise à jour distante
concurrente et garder branche et tag sur le même commit.

## What Changes

- Ajouter le remote GitHub local s'il manque et bloquer si son URL diffère.
- Récupérer les références puis publier la branche avec
  `--force-with-lease --set-upstream`.
- Publier et vérifier le tag annoté associé sans forçage après la branche.
- Conserver la force avec lease Forgejo et le push normal GitLab.
- Aligner les sept prompts directs et pilotés, OpenSpec et leurs références.
