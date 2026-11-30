# GIT07 — Remplacement forcé des branches distantes des sessions de codage

## Objectif

Aligner les sept prompts de codage directs et pilotés sur un commit local
couvrant tous les chemins non ignorés du projet, puis remplacer dans l'ordre
Forgejo, GitHub et GitLab chaque branche distante configurée par ce commit.

## Motivation

La politique actuelle protège les branches divergentes par un lease. Le besoin
est de rendre chaque branche distante déclarée identique à l'état local complet,
quel que soit son historique ou son contenu, tout en conservant l'ordre des
étapes de clôture et la vérification du SHA après publication.

## Portée

- Appliquer le remplacement forcé à SCM, ISM, CISM, SCMP, ISMP, CISMP et ACSP.
- Conserver l'ordre archivage, statistiques, nettoyage conditionnel, commit
  local, Forgejo, GitHub, GitLab.
- Publier chaque branche configurée avec `git push --force` vers son ref exact.
- Mettre à jour la spécification et les références documentaires communes.

## Hors périmètre

- Modifier l'ordre de clôture ou les variables de destination.
- Publier vers une branche ou une destination non déclarée.
- Créer un commit vide ou utiliser `git push --mirror`.
