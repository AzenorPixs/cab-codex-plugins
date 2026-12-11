## Pourquoi

Le parcours TED des déploiements Web actifs doit admettre les entrées publiques
qu’un propriétaire de projet protège contre la lecture par d’autres comptes.
Le prévol échoue lorsque la copie des entrées s’exécute sous le compte du RUN
et que celui-ci ne peut pas lire les fichiers déclarés.

## Évolution

Transférer les entrées publiques exactes déclarées par l’adaptateur depuis
l’identité du propriétaire du projet vers l’atelier. Le build se déroule
toujours sous l’identité du RUN. Les permissions du projet restent intactes.
