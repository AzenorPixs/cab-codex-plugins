## Pourquoi

La fiche d’une instance PostgreSQL permet de consulter et d’éditer les bases, mais la création d’une base et de son accès demande encore une opération séparée sur l’hôte.

## Changements

- Ajouter un Overview de création pour les administrateurs, avec un rôle dédié, les droits de base et un mot de passe générable.
- Autoriser cette création sur le cluster CAB en conservant les protections des objets existants.
- Intégrer les bases cochées à l’inventaire et déclencher la publication du modèle DEVOPS.md général, puis la régénération des relevés des projets.

## Impact

Fiche DevOps, API et moteur des instances PostgreSQL, collecte DEVOPS.md et documentation du parcours. Les archives de gestion des instances, des droits et du modèle DEVOPS.md restent les références historiques.
