# Reprendre le RUN d’origine après livraison du change par sa reprise

Code non attribué.

## Why

Le RUN TED d’origine est resté bloqué en Implémentation alors qu’une
reprise liée a livré le change. Son reçu initial doit rester vérifiable
et son parcours doit reprendre au véritable point d’arrêt.

## What Changes

- Inspecter et rouvrir le RUN d’origine à l’étape enregistrée.
- Vérifier les sources reprises, produire ses contrôles et passer les étapes restantes.
- Rattacher la livraison existante au seul passage Publication, puis sceller la clôture du RUN d’origine.

## Impact

- Capacité `system-platform`, orchestration et finalisation CAB.
- La livraison et l’installation du correctif suivent CICDF et CABU.
