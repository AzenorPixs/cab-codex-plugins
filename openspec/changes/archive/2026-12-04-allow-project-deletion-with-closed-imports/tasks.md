# Tâches

- [x] Vérifier la clôture du RUN importé lors de la suppression complète.
- [x] Purger les enregistrements du projet en conservant l’instantané SQLite hérité.
- [x] Vérifier la suppression complète, la purge seule et le refus sans preuve.

Le 4 décembre 2026, le contrôle CAB `delete-legacy-check-01` a vérifié
ces trois cas sur PostgreSQL isolé, ainsi que la conservation du projet
voisin et de l’instantané partagé.
