# GIT06 — Exclure les fichiers ignorés déjà suivis du commit complet

## Why

`git add -A -- .` respecte `.gitignore` pour les chemins non suivis, mais ne
retire pas du dépôt ceux déjà suivis avant l'ajout d'une règle d'ignorance.
Les prompts doivent donc garantir qu'aucun chemin correspondant à
`.gitignore` ne subsiste dans le nouvel arbre du commit.

## What Changes

- Inspecter les seuls chemins suivis de l'index qui correspondent aux règles
  d'exclusion, sans lire leur contenu.
- Les retirer de l'index avec `git rm --cached`, en laissant les copies locales
  intactes, avant `git add -A -- .`.
- Conserver le blocage si la vérification montre qu'un chemin ignoré demeure
  dans l'index après le retrait.
- Appliquer ce traitement aux sept prompts de codage directs et pilotés.
