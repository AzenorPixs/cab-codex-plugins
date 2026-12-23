## Motivation

L’avance de la base d’un worktree privé de RUN peut recréer des fichiers en appliquant l’umask restrictif du service, y compris dans un worktree partagé avec le codeur. L’atelier perd alors la lecture des sources. Le RUN déclarant APT a été clôturé bloqué après deux échecs de qualification attestés, alors que le défaut d’accès était réparable.

## Périmètre

- Appliquer à la réconciliation Git la politique de partage vérifiée du worktree.
- Réconcilier une qualification interrompue par un défaut d’accès attribuable au réalignement, et rouvrir le passage du même RUN sur preuves.
- Conserver les échecs, les clôtures antérieures, les réservations et les protections relatives aux effets incertains.

Les archives de réconciliation du worktree, de compatibilité des droits POSIX et de reprise après livraison restent les références de leurs parcours. Ce change complète leurs garanties pour un défaut d’accès avant publication.
