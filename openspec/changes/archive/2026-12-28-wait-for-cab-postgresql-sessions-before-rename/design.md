## Attente et diagnostic

Le contrôle PostgreSQL commun observe les connexions aux anciens rôles dans la transaction de renommage. Il rafraîchit l’état des sessions avant chaque lecture. Le contrôle final précède immédiatement le renommage. Si l’attente atteint trente secondes, la transaction échoue avec un état SQL réservé et le diagnostic public correspondant. Un échec d’une autre nature garde son diagnostic habituel.

Aucune connexion n’est arrêtée par l’installateur. Les contrôles de collision, de propriété et de sauvegarde continuent de s’appliquer.

## Qualification

Le banc reproduit une fermeture tardive, un refus avec connexion persistante et une reprise après fermeture. Les cas existants qualifient le premier démarrage, le parcours ordinaire, la restauration et le slot Electric. La livraison et l’activation sont vérifiées par CICD et CABU.
