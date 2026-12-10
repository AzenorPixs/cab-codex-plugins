## Pourquoi

Une livraison en état `UNKNOWN` ou `PARTIAL` occupe actuellement l’unique emplacement du projet. Elle peut empêcher un autre RUN de construire ses artefacts alors que les effets à réconcilier portent sur une autre ressource.

## Changement

- Admettre plusieurs candidats CICDF qualifiés d’un même projet et construire leurs artefacts en parallèle.
- Persister les réservations des effets partagés et réconcilier chaque effet sur son reçu.
- Protéger les références Git, les versions publiées, les pointeurs d’artefacts et l’activation contre les écritures concurrentes ou obsolètes.
- Conserver les protections des reçus historiques et les archives OpenSpec.

## Impact

Le moteur de Publication, les reprises Git, la Fabrique et CABU utilisent des preuves corrélées au RUN, à la livraison et au candidat. Une migration additive prépare les réservations avant le retrait de l’unicité globale.
