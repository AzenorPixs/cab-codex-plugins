## Navigation

L’inventaire des clusters fournit leur nom, leur majeure et leur état. Le menu et les blocs partagent la construction des liens. Un nom unique ouvre directement sa fiche. En cas d’homonymie, la majeure complète le lien. L’ancienne route par majeure n’ouvre plus de fiche. Le détail réutilise l’API existante avec la majeure et le nom du cluster résolu.

## Protection

Le moteur expose l’état protégé dans l’inventaire et dans le détail. Les écritures résolvent le cluster sous le verrou existant et appliquent la protection avant toute mutation. La lecture conserve les chemins et tailles par base ainsi que les droits d’accès existants.

## Provenance OpenSpec

- manage-devops-database-instances fournit la navigation des fiches, les données par base, les réglages et l’administration des droits et rôles. Ses tests de régression sont repris et les nouvelles règles de navigation et de protection sont requalifiées.
- manage-devops-postgresql-versions et restrict-devops-postgresql-catalogue fournissent les exigences et recettes du catalogue APT. Le scénario de présentation est actualisé. Les variantes, opérations, reçus et protections des paquets restent couverts par leurs archives.
- align-devops-package-pages-with-cab et edit-devops-package-metadata-and-home fournissent le modèle de menu et de Maison par rubrique. Leurs fonctions de catalogue restent documentées dans leurs archives.
- Le référentiel des comptes PostgreSQL de CAB continue de définir le rôle applicatif cab. Le présent change protège son cluster depuis DevOps.
