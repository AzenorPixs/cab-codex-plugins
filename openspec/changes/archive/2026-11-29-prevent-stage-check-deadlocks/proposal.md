## Pourquoi

Des interblocages PostgreSQL ont interrompu une ouverture d’étape et la collecte de deux résultats d’archivage. Un redémarrage a établi l’arrêt des exécuteurs, mais CAB ne pouvait pas réconcilier ces reçus.

## Changements

- Rendre les verrous de projection compatibles avec la vérification PostgreSQL des références étrangères.
- Conserver le résultat d’un contrôle local quand son événement de démarrage ne peut pas être projeté.
- Qualifier la réconciliation administrative des contrôles locaux d’archivage interrompus lors d’un démarrage précédent.
