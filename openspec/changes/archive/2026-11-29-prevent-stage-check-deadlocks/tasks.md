## Réalisation

- [x] Corriger les verrous de projection et vérifier leur compatibilité sous PostgreSQL.
- [x] Préserver le résultat des contrôles et renforcer la reprise administrative sur preuves.
- [x] Qualifier le correctif, la reprise et l’intégration PostgreSQL.

## Vérifications du 29 novembre 2026

- PostgreSQL isolé : 84 tests réussis, dont compatibilité des références étrangères, sérialisation des écrivains, conservation du résultat après erreur SQL et reprise après redémarrage.
- Reçu CAB `STAGE-974-7-ccab-postgresql`, opération 1399.

## Sous-lots

- Code non attribué · `prevent-stage-check-deadlocks` · Verrous de projection, reçus locaux et reprise administrative.
