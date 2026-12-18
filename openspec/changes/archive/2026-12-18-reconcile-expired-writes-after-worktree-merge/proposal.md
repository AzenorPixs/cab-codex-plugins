## Why

Une branche commune peut avancer pendant l’interruption d’un RUN dont les réservations ont expiré. Un chemin à la fois modifié en amont et dans le worktree du RUN peut rester fusionnable et bloquer la reprise actuelle.

## What Changes

- Admettre une preuve de fusion du worktree avant la reprise de ses réservations expirées.
- Préserver les sources, l’index et le même RUN jusqu’à la réacquisition.
- Réutiliser la fusion du worktree et la qualification du cycle CAB.
