# Préserver la continuité et le report d’un candidat TED

## Why

Une copie TED peut être admise alors que son éditeur ne sait pas traverser les
parents de l’atelier. Le report d’une copie de déploiement doit respecter la
racine d’écriture du RUN. Une mise à jour du moteur peut aussi interrompre une
qualification en cours si la vérification dépend encore du paquet installé.

## What Changes

- Réutiliser la traversée du lecteur commun et la vérifier après le prévol.
- Utiliser la racine d’écriture attestée pour le report et sa preuve.
- Requalifier une copie de paquet sur sa référence admise après changement
  du moteur, en conservant le RUN, ses réservations et ses reçus.

## Impact

Moteur et contrats TED, en direct ou en pilotage. Les propriétés de sécurité
existantes s’appliquent à chaque projet, profil et RUN concerné.
