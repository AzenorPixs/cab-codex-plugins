## Motivation

La rubrique Base de données doit présenter les catégories sous le titre Instances, avec un accès direct au contenu PostgreSQL actuel.

## Périmètre

- Afficher Docker, MariaDB et PostgreSQL dans cet ordre sous Instances.
- Ouvrir PostgreSQL par défaut avec les blocs, le catalogue, les liens et les opérations existants.
- Afficher « Inventaire non disponible » dans les panneaux Docker et MariaDB.
- Permettre la sélection au clavier et à la souris.

## Références OpenSpec

Le delta modifie les métadonnées des instances dans `system-platform`. Les archives `manage-devops-database-instances`, `fix-devops-database-instance-navigation-and-protection` et `polish-devops-database-instance-cards` documentent les blocs, les liens et la protection du cluster de CAB. Les archives `manage-devops-postgresql-versions` et `restrict-devops-postgresql-catalogue` documentent les actions du catalogue. Le change `wrap-interface-tabs` couvre la présentation des onglets à largeur réduite. Les recettes de ces archives restent référencées dans leurs tâches.

## Impact

La modification porte sur l’interface et ses vérifications. Le retour à la génération Web de référence permet le repli TED.
