# Rattachement des reçus à la branche de forge — code non attribué

## Why

La lecture filtrée utilisée par l’observation des forges omet la branche,
qui entre dans la signature du dépôt cible. Les reçus d’un dépôt dont la
branche est déclarée sont alors écartés du minimum vérifié.

## What Changes

- Partager les champs d’identité entre l’observation et la signature.
- Qualifier un reçu à partir de la lecture effective de `project.env`.
