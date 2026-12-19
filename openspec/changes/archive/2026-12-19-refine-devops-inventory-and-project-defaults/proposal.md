# Relevés DEVOPS 0.9 et paramètres de test des projets

## Why

Le modèle général DEVOPS ne distingue pas la plateforme détectée, les sondes des bancs et les inventaires propres à chaque dépôt. Une copie de projet ne possède actuellement pas la référence qui permet de comparer son modèle avec la version courante.

## What Changes

Produire le modèle DEVOPS 0.9 sur disque, avec plateforme détectée au démarrage, titres validés, provenance et résultats TPM séparés. Enrichir les relevés des projets avec leurs inventaires, en conservant l’empreinte du modèle utilisé. Administrer les valeurs de test LXC et PostgreSQL en protégeant les secrets.

Le change reprend les exigences pertinentes de complete-project-template-catalog, fix-devops-regeneration-feedback, add-devops-navigation et sync-administration-project-settings. Les archives et les preuves initiales sont conservées.
