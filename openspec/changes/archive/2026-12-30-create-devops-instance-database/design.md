## Création sur l’instance

Le serveur valide le nom PostgreSQL normalisé en minuscules, l’identifiant du nouveau rôle et les trois droits autorisés. La base est préparée sous un nom interne avec les connexions désactivées. PostgreSQL applique la création du rôle et les ACL avec le renommage final dans une seule transaction. CAB conserve la référence par instance et OID et chiffre le mot de passe avec le service de chiffrement des identifiants. Le rôle utilise SCRAM. L’API ne restitue aucun matériel d’authentification.

## Inventaire DevOps

L’inventaire recoupe le drapeau CAB et l’identité de la base réellement présente. Le travail de génération périodique constate un changement d’inventaire sans attendre l’échéance quotidienne. Il publie d’abord le modèle général. Le mécanisme de réconciliation du modèle régénère ensuite les relevés des projets admissibles, avec reprise en cas de protection temporaire. Le nouveau bloc du modèle est conservé pendant l’enrichissement des relevés par projet.

## Références et qualification

Les archives manage-devops-database-table, fix-devops-database-table-actions-and-users et fix-devops-database-instance-navigation-and-protection définissent les protections et l’édition existantes. L’archive rebuild-project-devops-from-current-model définit la réconciliation des relevés. Les contrôles de création et de régénération exigent des preuves propres à ce change.
