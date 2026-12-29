## Motivation

Le bloc du cluster de CAB peut proposer de retirer sa propre majeure PostgreSQL. L’inventaire et le moteur APT doivent partager la protection du serveur et du port configurés dans Administration / Base de données.

## Périmètre

- Présenter sur 1, grisé, l’interrupteur de l’instance qui héberge CAB.
- Retirer l’action de désinstallation proposée pour sa majeure et refuser le plan avant effet.
- Vérifier le retrait d’une autre majeure et la conservation des usages du cluster protégé.

Le delta complète l’exigence existante de `system-platform`. Les archives sur les versions PostgreSQL et la protection des réglages sont conservées. Aucune migration n’est nécessaire.
