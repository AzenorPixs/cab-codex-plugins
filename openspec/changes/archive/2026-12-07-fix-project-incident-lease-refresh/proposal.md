# Actualiser les baux dans le registre des incidents

## Why

Le registre suspend son rafraîchissement HTTP quand le flux Electric est
disponible. Sans nouveau rendu, le passage de l’échéance d’un bail reste
invisible dans le tableau et dans la fiche.

## What Changes

- Actualiser l’affichage à l’échéance et recalculer la prochaine échéance
  quand le registre reçoit un bail renouvelé.
- Lier la disponibilité Electric à l’abonnement courant et limiter le
  rafraîchissement périodique HTTP aux périodes d’indisponibilité.
- Vérifier les transitions dans un navigateur avec des données synthétiques.

## Impact

Le composant de registre par projet et global, sa recette navigateur et la
spécification `system-platform` sont concernés.
