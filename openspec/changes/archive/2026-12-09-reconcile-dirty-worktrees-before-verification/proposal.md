## Objectif

Permettre au même RUN de franchir l’étape Vérifications après une avance de
la branche cible qui modifie aussi des fichiers du worktree.

## Évolution

- Préparer une fusion à trois voies dans des index temporaires avant la qualification.
- Appliquer le résultat compatible au worktree du RUN et constater les écritures concernées.
- Restituer les chemins incompatibles sans appliquer de résolution arbitraire.

## Preuves

L’incident CCAB-WORKTREE-STAGE7-20261209 et le RUN d’épinglage
établissent le blocage avant qualification. L’archive
`reconcile-qualified-git-worktree-baselines` reste la preuve du parcours
de publication après qualification.
