## Why

Trois RUN étaient archivés alors que leur retrait de worktree, différé pour contenu local, était toujours en attente.

## What Changes

Exiger l’absence de la copie privée, du rattachement Git et de sa branche avant l’archivage définitif d’un change terminé et de sa session. Conserver la copie d’un change effectivement ouvert pour sa reprise. Garder la demande CABU en attente du retrait sur la livraison existante.
