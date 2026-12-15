# Conception

Un aperçu Git rapide est appliqué par avance directe seulement si le worktree est encore propre. Pour un worktree avec des fichiers locaux, CAB applique le rapprochement à trois voies lié à l’empreinte de l’aperçu. Le moteur vérifie l’ascendance, les préimages et la tête avant de déplacer la référence. Un conflit reste une décision explicite.

Pour un prévol Web déjà réussi, la commande TED de réalignement compare l’empreinte du reçu, les versions et l’identité de la cible. Elle exige les réservations de la cible et l’absence d’édition, de bascule ou de qualification. CAB vérifie le nouveau paquet, le Web, le runtime et le schéma effectivement actifs. Le candidat renouvelé est construit à part. Son point de restauration remplace celui de la version antérieure uniquement après vérification. Le reçu antérieur reste consultable.

Les tests couvrent un rapprochement avec des fichiers locaux, le refus d’un aperçu périmé, le renouvellement d’une cible Web avec PostgreSQL et les refus lorsque des écritures ou la cible divergent.
