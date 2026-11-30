# GIT05 — Aligner le commit local et le tag des prompts de codage sur le flux Git de référence

## Why

Les prompts doivent préciser la séquence locale de Git : identité propre au
dépôt, indexation avec `git add .`, contrôle de l'index, commit puis tag annoté.
L'absence de changements indexés ne doit créer ni commit ni tag. La règle doit
rester compatible avec l'exclusion des chemins `.gitignore`, y compris ceux
qui étaient déjà suivis.

## What Changes

- Définir la séquence de commit local et de tag de l’agent de codage.
- Enregistrer `user.name` et `user.email` avec `git config --local`.
- Générer par défaut un message horodaté `YYYY.MM.DD.HH.MM` et le tag
  annoté `v<horodatage>`.
- Retirer de l'index les chemins déjà suivis ignorés avant `git add .`.
- Corriger l'exigence OpenSpec qui interdisait encore les pushes forcés.
- Aligner les sept prompts et leurs références communes.
