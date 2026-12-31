## Preuve de reprise

Le RUN rapproche chaque observation historique de la frontière courante. Une avance déjà faite exige un reçu de réconciliation du même RUN, postérieur aux observations, avec une base privée initiale et une tête d’arrivée exactes. Seul un index en attente peut bénéficier du parcours. Les chemins expirés doivent conserver leur empreinte et ne pas appartenir aux chemins modifiés par l’avance. Les protections sur les réservations, les effets incertains, la tête, l’index partagé et le worktree restent applicables avant l’aperçu, son application et la nouvelle tentative.

La réconciliation générale refuse une nouvelle avance si le passage requiert déjà le parcours des baux expirés. Les archives `reconcile-expired-writes-after-worktree-merge`, `recover-expired-writes-with-reviewed-worktree-resolution` et `reconcile-expired-ted-review-writes` conservent leurs scénarios et preuves. Le delta ajoute le cas d’une avance générale déjà attestée et son observation sans rejeu.
