# Imposer l’atelier de test sous /tmp et le nettoyage du RUN

## Why

Des profils Chromium de recette ont été versionnés sous deux anciens
répertoires de travail. Plusieurs prompts permettent encore leur création
dans les sources et TED lance les tests depuis le dossier déployé.

## What Changes

- Utiliser un atelier isolé sous /tmp pour les écritures des tests.
- Exposer les sources et la cible TED en lecture seule aux tests.
- Aligner le protocole et le catalogue et vérifier l’étape Nettoyage.
- Retirer de Git les deux répertoires suivis et contrôler l’arbre candidat.
