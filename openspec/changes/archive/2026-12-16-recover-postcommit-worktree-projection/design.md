# Conception

Le moteur vérifie l’égalité du reçu de projection et des preuves de nettoyage persistées pour la livraison. Le nouveau constat doit confirmer que les conflits de réservation ont disparu et ne doit retenir que des chemins historiquement bloqués. L’aperçu conserve l’empreinte du constat et la commande reprend son contrôle de concurrence sous le verrou Git.

La continuation repart du commit attesté. Elle revérifie la projection et les références dans leur périmètre, passe par les contrôles de retrait du worktree puis reprend les envois normaux. Le reçu de blocage et le reçu d’admission conservent leur provenance.
