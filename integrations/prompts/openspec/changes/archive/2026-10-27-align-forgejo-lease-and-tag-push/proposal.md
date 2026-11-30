# GIT02 — Aligner la publication Forgejo des prompts sur le flux Git de référence

## Why

La publication Forgejo doit conserver une protection contre les mises à jour
distantes concurrentes, établir le suivi de branche, gérer le remote local
depuis les variables déclarées et publier le tag annoté créé avec le commit.
La règle actuelle de remplacement forcé inconditionnel ne correspond pas au
flux Forgejo de référence.

## What Changes

- Créer ou réaligner les URL de récupération et de push du remote Forgejo local.
- Récupérer ses références avant le push de branche.
- Employer `--force-with-lease --set-upstream` pour une branche existante et un
  lease explicite d'absence au premier push.
- Publier et vérifier le tag annoté sans forçage après la branche.
- Conserver le remplacement forcé actuel pour GitHub et GitLab.
- Aligner les sept prompts directs et pilotés et les références communes.
