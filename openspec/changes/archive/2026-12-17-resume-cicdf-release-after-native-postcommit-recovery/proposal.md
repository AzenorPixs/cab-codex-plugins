# Reprendre une release CICDF après une reprise native postcommit

## Why

La reprise ciblée après initialisation automatique du jalon projet refuse certains reçus CICDF déjà repris par `session_effect resume`. Les marqueurs conservatoires sur les étapes et l’effet Git du commit de reprise sont alors les preuves applicables.

## What Changes

Étendre `git-delivery-recovery` pour rapprocher l’intention historique, les étapes et le commit de reprise sur le même RUN et le même reçu. Qualifier sur HVP1 l’enchaînement réel des deux reprises avec le moteur Docker de l’hôte. Le RUN correctif porte la validation `ccab-synscope-4223-demarrage-valide-001`. Code de lot non attribué.
