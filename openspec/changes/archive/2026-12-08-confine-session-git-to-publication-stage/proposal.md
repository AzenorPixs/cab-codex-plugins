# Opérations Git à l’étape Publication

## Why

Le protocole permettait d’indexer les fichiers d’un change neuf avant son archivage. Les anciens chemins pouvaient alors rester dans l’index isolé après le déplacement OpenSpec et bloquer la livraison.

## What Changes

- Conserver les preuves d’écriture pendant les étapes de travail.
- Réserver l’indexation de livraison, le commit et la publication à l’étape 11.
- Préparer la liste des fichiers archivés à partir des preuves avant de lancer les effets Git.
