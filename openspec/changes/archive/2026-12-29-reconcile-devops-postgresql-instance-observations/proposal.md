## Pourquoi

Quand `listen_addresses` prend sa valeur PostgreSQL par défaut, `pg_conftool` signale l’absence de la directive par un code de retour non nul. L’inventaire CAB interrompt alors la collecte avant la lecture SQL et le stockage des métadonnées. Le formulaire de l’instance protégée reçoit deux champs vides.

## Périmètre

- Réconcilier la configuration et l’observation SQL pour chaque cluster PostgreSQL découvert, y compris si l’adresse d’écoute est implicite ou si la lecture de la configuration échoue.
- Conserver la protection API et l’Overview en lecture seule du cluster utilisé par CAB.
- Qualifier le portail actif et relire la projection PostgreSQL, sans migration.

L’exigence « Métadonnées des instances PostgreSQL dans DevOps » de `system-platform` couvre déjà le comportement attendu. Les archives `manage-devops-database-instances`, `fix-devops-database-instance-navigation-and-protection`, `polish-devops-database-instance-cards` et `allow-read-only-cab-instance-overview` restent les références historiques de la collecte, de la protection, de la présentation et de sa recette.
