# Compteurs de publication près des logos du projet — code non attribué

## Why

Le bloc Projet et l’Overview doivent afficher les mêmes nombres
d’artefacts distincts encore disponibles sur les forges.

## What Changes

- Afficher l’inventaire courant près des logos Docker et paquets et dans
  l’Overview, sans doublons entre forges.
- Compter les images par digest et les paquets par nom et version.
- Projeter le résultat par PostgreSQL et Electric. Conserver séparément
  les faits et preuves historiques.
