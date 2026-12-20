# Réactualiser les droits POSIX à la demande

## Why

Un administrateur doit pouvoir lancer immédiatement la convergence POSIX
des deux racines sans attendre l’heure de la passe quotidienne. Le créneau
automatique est tiré chaque jour pour répartir les parcours dans le temps.

## What Changes

- Ajouter « Réactualiser les droits POSIX » à côté d’« Enregistrer ».
- Exécuter séquentiellement les demandes manuelles et la maintenance
  journalière, avec un état lisible et un créneau UTC persistant.
- Conserver les protections, le compte, le groupe, les modes et la
  déduplication des racines du change POSIX initial.
