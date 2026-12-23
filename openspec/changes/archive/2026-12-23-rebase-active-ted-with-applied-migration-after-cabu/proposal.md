## Motivation

Une migration additive TED peut être appliquée et recevoir des données avant que le RUN ait reporté ses sources. Un CABU suivant doit pouvoir conserver cette migration en vue de la reprise du RUN.

## Périmètre

Étendre la reprise du contrôleur PostgreSQL géré au cas d’une migration additive attestée, sans modifier son schéma acquis. Conserver le plan et les points de restauration. Protéger les cas incertains ou divergents.
