## Réalisation

- [x] 1. Préserver la politique d’accès dans les parcours de réconciliation du worktree.
- [x] 2. Admettre le retour au passage de qualification du même RUN sur des preuves concordantes et conserver son reçu de blocage.
- [x] 3. Qualifier les variantes de partage, les refus et l’idempotence. Valider OpenSpec et les cadrages associés.

## Preuves

Les reçus `STAGE-1276-8-worktree-recovery-tests` et
`STAGE-1276-8-worktree-recovery-spec` couvrent 18 tests dans l’atelier et
la validation OpenSpec stricte. Les tests contrôlent la matérialisation Git
sous modes partagé et privé, le filtrage des refus EACCES, la réouverture
du même RUN et la réutilisation idempotente du reçu. Le RUN déclarant reste
la preuve attendue de reprise sur le moteur activé.
