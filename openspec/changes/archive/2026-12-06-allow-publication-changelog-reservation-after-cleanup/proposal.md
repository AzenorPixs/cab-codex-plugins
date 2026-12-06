# Réserver le changelog après le nettoyage

## Why

Le garde Git de CAB traite le passage Nettoyage conservé comme s’il était encore actif. Il refuse ainsi la réservation interne de l’Action Changelog à l’ouverture de Publication, même après validation de l’étape 10.

## What Changes

Borner l’exception de réservation à la racine `CHANGELOG.md` et à la tentative d’ouverture de l’Action, après un nettoyage réussi et validé. Préserver le refus des autres réservations et la reprise sur le même RUN après un refus sans effet.

Créer le passage Publication avant toute validation de l’Action et conserver le brouillon conforme lors de la reprise du même RUN.

Après le retrait confirmé de l’index, utiliser le reçu de l’Action et le commit publié pour vérifier la restitution du changelog à la Clôture.
