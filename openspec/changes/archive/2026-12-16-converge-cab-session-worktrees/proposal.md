## Objectif

Faire converger l’alignement vers zéro worktree secondaire et zéro branche de
session résiduelle en dehors des changes ouverts et des sessions actives ou en
pause. Le dépôt principal reste en service.

## Périmètre

Étendre le parcours Git Web, le retrait sur preuve et les demandes de décision.
Conserver le cycle de publication et les reçus de retrait existants. L’archive
`2026-12-16-align-cab-session-branches` fournit le parcours et sa recette.
Les archives `2026-12-14-reconcile-published-worktree-before-closure`,
`2026-12-16-recover-postcommit-worktree-projection` et
`2026-12-16-recover-versioned-worktree-retirement` fournissent les contrôles
de projection, de préimages et de reprise. Leurs propres scénarios de
publication et leurs reçus restent conservés à la source.
