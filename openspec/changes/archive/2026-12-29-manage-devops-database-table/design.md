## Interface

Le tableau réutilise le catalogue et les éditeurs de droits et de rôles. L’état Devops est exposé avec un libellé accessible. La confirmation de suppression nomme l’instance et la base et indique que l’action est définitive.

## Identité et protection

Le moteur identifie la base par le cluster, le nom et l’OID observé. Il conserve le drapeau dans le JSON des métadonnées du cluster. Le catalogue et les mutations utilisent la même règle de protection. Une suppression passe par la connexion de maintenance et laisse PostgreSQL refuser les bases en cours d’utilisation.
