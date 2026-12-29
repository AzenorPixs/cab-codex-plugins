## Conception

Le tableau affiche les rôles de connexion propriétaires ou bénéficiaires d’une ACL PostgreSQL directe ou héritée sur la base. Les droits de PUBLIC et le statut de superutilisateur seuls sont exclus. L’Overview conserve le catalogue des rôles de connexion pour accorder un premier droit.

Sur le cluster utilisé par CAB, l’Overview peut gérer les droits par base. Le serveur protège les droits nécessaires au compte applicatif. Les réglages d’instance, la modification des rôles et les suppressions protégées suivent leurs contrôles existants. Aucune migration n’est nécessaire.
