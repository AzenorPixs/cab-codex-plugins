# Pourquoi

Un premier commit dans CAB laisse les forges configurées sans dépôt distant lorsque leurs namespaces n’ont pas encore été initialisés manuellement. CAB doit pouvoir créer ces dépôts vides, puis proposer l’envoi de l’historique dans son parcours de synchronisation.

## Changements

- Initialiser en privé les dépôts absents de GitHub, Forgejo et GitLab après le premier commit local réalisé dans CAB.
- Afficher sur chaque carte l’état observé du dépôt et le résultat de l’initialisation.
- Prévoir dans la synchronisation locale vers la forge le premier envoi, avec création confirmée si le dépôt manque encore.
- Conserver par forge les résultats de création, d’envoi et de vérification et reprendre après réconciliation.

## Capacités modifiées

- `system-platform` : observation, création et premier transfert des dépôts de projet.

La validation utilise des API simulées et des dépôts Git de test. L’opération effective sur les forges OpenIAM relève d’un mandat séparé.
