## Pourquoi

Une réconciliation générale peut faire avancer l’index privé après l’expiration de baux d’écriture. Le refus ultérieur de reprise laisse alors le même RUN sans passage admissible malgré un worktree réconcilié.

## Quoi

- Rattacher la reprise d’une avance déjà faite au reçu CAB exact, avec preuve des fichiers, de la tête et de l’index.
- Refuser la réconciliation générale avant effet lorsqu’une reprise spécialisée protège déjà des écritures expirées.

## Capacité modifiée

- `publication-cycle` : reprise des écritures expirées du worktree privé.

## Impact

Le moteur conserve les reçus existants et utilise son admission habituelle pour la nouvelle tentative. Aucun changement de schéma ni de format des anciens reçus.
