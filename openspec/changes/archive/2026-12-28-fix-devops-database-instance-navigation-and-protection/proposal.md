## Why

Les liens de la rubrique Base de données utilisent la majeure PostgreSQL là où l’utilisateur choisit une instance. Le cluster qui héberge CAB doit rester consultable en lecture seule.

## What Changes

- Ramener Maison à la rubrique Base de données et afficher les instances actives dans son menu partagé.
- Afficher Instance(s) et les noms cliquables dans les blocs, sans lignes Serveur et Port.
- Afficher les données du cluster cab à /devops/database/cab et retirer l’ancienne fiche PostgreSQL 17.
- Protéger les réglages, droits et rôles du cluster utilisé par CAB jusque dans le moteur d’écriture.

## Impact

Les liens de fiche par majeure sont remplacés par des liens par nom. Le delta actualise trois exigences de system-platform. Le modèle de données et les opérations du catalogue APT sont conservés.
