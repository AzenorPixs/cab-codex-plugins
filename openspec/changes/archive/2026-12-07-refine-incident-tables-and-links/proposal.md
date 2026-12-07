# Améliorer la lecture et la navigation dans les registres d’incidents

Code non attribué.

## Why

Les registres global et par projet partagent un tableau. Les identifiants et les dates doivent rester entièrement lisibles quand la place se réduit. L’overview doit aussi permettre de rejoindre le projet et la session de codage associée.

## What Changes

- Afficher une coche verte avec le libellé accessible « Résolu » dans les deux registres.
- Ajuster les colonnes ordinaires à leur contenu et donner l’espace restant au résumé, limité à trois lignes avec une ellipse. Utiliser la présentation compacte lorsque les colonnes ordinaires dépassent la place disponible.
- Afficher le nom du projet comme lien dans l’overview et proposer un lien vers la session de codage associée au RUN lorsqu’elle existe.

## Impact

- Capacité `system-platform`, composant Incidents partagé et projection paginée des incidents. La relation existante entre le RUN et la session de codage suffit.
- Les archives des registres, de la suppression, du classement, du flux Electric et des baux restent les preuves des évolutions précédentes.
