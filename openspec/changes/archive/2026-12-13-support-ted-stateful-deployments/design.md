## Décisions

L’adaptateur installé par l’administrateur identifie la cible, le consommateur et les ressources protégées. Son exécuteur peut poursuivre ou exposer son état pendant le rechargement du consommateur. CAB fournit une identité d’opération et les empreintes des entrées autorisées. Les commandes et privilèges du déploiement relèvent de l’adaptateur installé.

Le prévol compare le Web servi, le runtime chargé et le schéma effectivement utilisé. Le plan de migration établit les objets affectés, le retour arrière et la protection des écritures de recette. CAB ne réserve le démarrage de la recette qu’à une révision dont les trois composants concordent.

Une intention durable précède la mutation. Le reçu d’un effet interrompu reste protégé jusqu’à observation de son état. Le report et la libération reposent sur une observation de la même révision que les essais ou sur la restauration vérifiée des trois composants.

## Données

Le premier parcours PostgreSQL limite la réversion au périmètre contrôlé de la migration additive. Une écriture hors périmètre, un écart d’identité ou l’impossibilité de préserver les données de l’application interdit la restauration automatique. Les preuves conservent les identifiants et empreintes nécessaires à la reprise sans exposer de secrets ni de données métier.

## Compatibilité

Le profil Web statique continue d’employer sa preuve et sa restauration actuelles. La provenance du paquet, la priorité des adaptateurs déclarés sur l’hôte et le contrôle de version restent applicables aux déploiements avec migration.
