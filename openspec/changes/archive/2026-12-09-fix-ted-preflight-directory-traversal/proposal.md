## Why

Le lecteur commun de TED ouvre les répertoires parents en lecture alors que
les ateliers CAB n’accordent au codeur que leur traversée. Un fichier autorisé
peut ainsi provoquer un repli du prévol.

## What Changes

- Ouvrir les répertoires traversés avec des descripteurs de chemin, sous le même UID.
- Préserver les contrôles des fichiers, des liens et des écritures réservées.
- Qualifier le frontend CAB seul et mixte, ainsi qu’un projet indépendant.

## Impact

Le lecteur est commun à tous les projets. Ce correctif ne change ni les
permissions des ateliers ni les prérequis de version, d’empreinte et de cadrage.
