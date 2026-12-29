## Réalisation

- [x] 1.1 Rendre l’éditeur de droits accessible sur toutes les lignes aux administrateurs et maintenir les restrictions des autres mutations.
- [x] 1.2 Filtrer le tableau par ACL PostgreSQL et protéger les droits nécessaires au compte applicatif.

## Qualification

- [x] 2.1 Valider OpenSpec, le moteur sur PostgreSQL isolé et le tableau sous Chromium et Firefox.
- [x] 2.2 Vérifier la révision active en TED et reporter les sources qualifiées.

## Preuves

- PostgreSQL 17 isolé, 13 tests réussis, reçu CAB `9ac8ec3738dad4378d7e232479610017217c820899d9a47b8a9ed3168a6e7474`.
- OpenSpec strict, reçu CAB `6959e30893f82ed8500378ff92b74de6f57365428dcaf22028572f24ff82f3da`.
- Chromium et Firefox à 390 et 1440 px, reçu CAB `253edab4789688d4abcc18d5fc9905081ca7c88bf9065f37f550983784dba426`.
- Portail et runtime actifs CAB 4.30.5, révision TED `f1847e7d5e6ac19cacb58ee004921ac93bea039289cec06957f8fd57c24aa0b5`. CAB a attesté le report après rapprochement de la source Python sur `8640ca37`.
