## Inventaire et rendu

Reprendre le drapeau par OID et nom introduit par manage-devops-database-table et utilisé dans create-devops-instance-database. Enrichir l’observation publique de la version et de l’adresse du serveur. Inclure ces observations dans la détection des changements du modèle.

La reconstruction reprend le modèle général courant selon rebuild-project-devops-from-current-model. La spécialisation retire les deux rubriques PostgreSQL du projet lorsque PROJECT_DB ne contient pas PostgreSQL.

## Variables du projet

Reprendre la lecture littérale et l’écriture atomique de refine-devops-inventory-and-project-defaults. Le bloc `# PostgreSQL de tests` est précédé d’une ligne vide et réutilisé s’il existe. Les anciennes affectations restent disponibles pour le nettoyage manuel.

L’accès enregistré au moment de la création de la base est déchiffré localement à partir du compte associé à son OID et à son nom encore déclarés Devops. CAB remplit uniquement les accès manquants ou vides, après contrôle de la destination et du compte qui recevront le secret. Les documents et les projections ne contiennent que les noms des clés.

## Preuves attendues

Vérifier OpenSpec, le rendu des instances distinctes, les bases activées et désactivées, l’adaptation PROJECT_DB, le provisionnement et l’absence de secrets dans le relevé. Qualifier la même révision sur le service actif via TED, puis publier la branche à version constante via GIT et NV.
