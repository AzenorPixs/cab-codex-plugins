# Reprendre le retrait interrompu du worktree d’une livraison

## Why

Une interruption PostgreSQL peut survenir entre le retrait Git du worktree
et son reçu. Le commit et sa projection sont déjà acquis mais le chemin
source n’existe plus. Une reprise ne doit pas dépendre de cette copie
privée pour prouver un état qui a déjà été observé sur le dépôt principal.

## What Changes

- Reprendre le nettoyage de façon bornée après un deadlock PostgreSQL.
- Rapprocher un retrait physique attesté et l’intention du même reçu
  avant de poursuivre uniquement les opérations de forge restantes.
- Refuser un retrait incomplet, une source divergente ou un effet aval
  incertain. Conserver les archives des mécanismes existants.
