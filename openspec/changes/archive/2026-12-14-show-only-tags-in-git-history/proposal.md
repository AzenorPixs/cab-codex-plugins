# Afficher uniquement les tags dans l’historique Git

## Why

Les branches et les références internes CAB apparaissent parmi les décorations des commits. Elles prennent la place du sujet et du change dans la liste.

## What Changes

Dans la liste des commits, limiter les décorations aux tags Git et omettre la colonne sur les lignes sans tag. Conserver la date, l’auteur, le sujet, l’identifiant du change, la sélection et la pagination. Les archives `hide-private-change-refs-in-git-history` et `record-change-in-git-commits` conservent leurs preuves.
