# GIT04 — Aligner la publication GitLab des prompts sur le flux Git de référence

## Why

Les prompts remplacent actuellement la branche GitLab avec `--force`. Le flux
de référence publie la branche avec un push normal et `--set-upstream`, puis pousse le
tag annoté séparément. Une divergence doit donc rester une erreur bloquante,
sans forçage, fusion ni rebase automatique.

## What Changes

- Ajouter le remote GitLab local s'il manque et bloquer si son URL ne correspond
  pas à la destination déclarée.
- Publier la branche par `git push --set-upstream` sans `--force` ni lease.
- Pousser ensuite le tag annoté sans forçage et vérifier qu'il désigne le SHA
  local.
- Aligner les sept prompts directs et pilotés, OpenSpec et leurs références.
