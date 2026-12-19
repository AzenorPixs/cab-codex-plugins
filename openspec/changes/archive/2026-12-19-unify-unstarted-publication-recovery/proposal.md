# Unifier la reprise de publication avant effet

## Why

Une livraison réconciliée sans effet peut prescrire le retour au Nettoyage alors que son changelog attesté et expiré exige la réouverture de la Publication. Le reçu 544 documente cette contradiction.

## What Changes

Unifier le calcul du passage et l’admission de la preuve du changelog. Reprendre le reçu et son index sur preuves. Retenter seulement les transactions PostgreSQL de démarrage et de projection arrêtées par 40P01 avant les effets.

Les contributions de recover-interrupted-publication-before-dispatch, reacquire-expired-write-leases-in-same-run et reconcile-expired-writes-after-worktree-merge restent attestées dans leurs archives. Requalifier les critères de reprise sans effet et de réservation concernés.
