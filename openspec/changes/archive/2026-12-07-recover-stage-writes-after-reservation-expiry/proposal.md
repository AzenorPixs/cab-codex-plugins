# Reprendre une tentative après l’expiration de ses baux de fichier

Code non attribué.

## Why

Après l’expiration d’une réservation de fichier, le passage suivant pouvait refuser
l’empreinte d’une écriture présente sur disque. Un arrêt sous BLOCKED obligeait alors
à traiter la suite dans un autre RUN.

## What Changes

- Renouveler les seuls baux d’une écriture native vérifiée.
- Observer les fichiers à la restitution et contrôler ces preuves lors de la reprise du même RUN.
- Prévenir la clôture pour la seule expiration et ajouter une réouverture administrative bornée des anciens blocages.

## Impact

- Les capacités OpenSpec `resource-reservations` et `system-platform`.
- Réservations Git, cycle par tentative et diagnostic de reprise.
