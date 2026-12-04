# Aligner la version effective d’un déploiement TED et ses sources

## Why

Le marqueur du paquet installé sert aujourd’hui à la fois au prévol TED et
aux contrôles pendant la session. Or l’état validé sur l’hôte évolue pendant
une session TED et doit être reporté dans les sources.

## What Changes

- Comparer les versions à l’admission et contrôler les fichiers par leurs empreintes pendant le travail.
- Aligner et vérifier la version effective du déploiement et des sources après le report, selon la politique du RUN.
- Qualifier les déploiements ordinaires et le catalogue CAB avec un paquet antérieur.
