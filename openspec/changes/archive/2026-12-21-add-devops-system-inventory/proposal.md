# Inventaire des paquets système dans DevOps

## Why

Le portail DevOps doit présenter les logiciels système par source et conserver le relevé de l’hôte dans PostgreSQL.

## What Changes

- Ajouter Système dans la colonne DevOps et Paquet dans le menu horizontal de Système.
- Afficher les inventaires APT, Github et Flatpak dans l’espace Paquet.
- Collecter les données locales en arrière-plan, les conserver dans la table PostgreSQL `devops` et les servir par une API authentifiée.

Le change prolonge la navigation décrite dans `add-devops-navigation`. Il reprend sa disposition et ses critères de navigation directe, de retour à l’accueil et de sélection active. Les preuves historiques `STAGE-1000-8-navigation-devops` et `STAGE-1000-8-openspec-devops` restent dans l’archive. Les collecteurs du relevé par projet restent régis par `complete-project-template-catalog`.
