# Retirer automatiquement un RUN direct remplacé au prévol

## Why

Une première tentative arrêtée au prévol peut rester visible comme RUN à clôturer après la livraison de son successeur.

## What Changes

- Admettre le remplacement explicite d’un RUN direct resté au prévol sans effet métier.
- Retirer automatiquement le premier RUN et sa copie Git privée admissible après la clôture livrée du successeur.
- Conserver le SID partagé, la livraison et le reçu de retrait. Protéger les effets incertains et les données concurrentes.
