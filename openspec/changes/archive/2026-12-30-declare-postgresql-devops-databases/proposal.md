## Why

Le relevé affiche encore la connexion de CAB ou les clés génériques du projet alors que l’inventaire des bases déclarées Devops existe par instance.

## What Changes

- Fonder la section PostgreSQL Serveur sur les seules bases déclarées Devops et séparer les instances par une ligne vide.
- Adapter les deux sections PostgreSQL du relevé et le provisionnement des variables à la liste PROJECT_DB.
- Ajouter les cinq clés du couple instance/base dans un bloc `# PostgreSQL de tests`, précédé d’une ligne vide, et conserver les anciennes affectations.
- Retirer les paramètres PostgreSQL génériques de l’administration DevOps.

## Impact

Le modèle général, les relevés des projets et les affectations privées de project.env évoluent. CAB ajoute les valeurs sous l’identité du projet et utilise l’accès destiné à la base enregistré dans CAB. Les archives de l’inventaire, du drapeau Devops et de la reconstruction des relevés sont conservées.
