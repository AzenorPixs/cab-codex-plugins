## Objectif

Faire converger les dépôts vers leur branche principale locale en retirant
les worktrees de session dont le travail est intégré. Exposer dans le bloc Git
l’alignement manuel et le nombre actuel de branches locales.

## Périmètre

- Pour un RUN avec worktree et change archivé, fusion locale en Publication,
  retour au Nettoyage pour retirer le worktree et sa branche, puis reprise de
  la même Publication afin de livrer le commit attesté.
- Aperçu « Alignement des branches », résultats détaillés et compteur actualisé
  à la sollicitation Git et une fois par jour à une heure tirée au sort.
- Conserver les protections des autres RUN, des branches extérieures et des
  fichiers locaux. La maintenance planifiée ne modifie aucune référence.

## Références reprises

Le report protégé de `reconcile-published-worktree-before-closure` s’applique
avant le retrait. Les reprises de `resume-publication-from-verified-boundaries`
et `recover-interrupted-git-publication-after-commit` conservent leurs reçus.
La dispense de `enforce-no-required-worktree-for-full-delivery` reste admise.
Les archives et leurs preuves sont conservées.
