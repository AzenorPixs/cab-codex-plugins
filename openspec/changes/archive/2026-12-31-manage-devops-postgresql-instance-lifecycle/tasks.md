## 1. Instances et paquets

- [x] 1.1 Afficher les clusters existants, piloter le service et expliquer la protection.
- [x] 1.2 Créer une instance nommée via le catalogue et les paquets liés, avec validation serveur et port.
- [x] 1.3 Éditer la source avec le parcours APT et protéger la majeure de CAB.

## 2. Validation, report et publication

- [x] 2.1 Valider les mutations, les erreurs, les régressions et OpenSpec.
- [x] 2.2 Vérifier Chromium et Firefox, puis qualifier et reporter la révision du portail actif.

## Preuves

- Nouveau candidat fusionné sur CAB 4.31.14, reçus 4009, 4010 et 4011. Les révisions et preuves antérieures sont conservées dans le RUN.
- Bascule exclusive TED et révision Web `928566961542bd887f3e57892ee1436cf105f49796c1442889b9b971591c065c` vérifiées sur le portail actif. Le contrôleur a confirmé le runtime sur le même schéma PostgreSQL.
- Chromium et Firefox à 390 et 1440 px, suites PostgreSQL et APT isolées et OpenSpec strict, reçus TED hôte 4012, 4013 et 4014. Les essais de mutation utilisent des données de recette.
- Retour administrateur vérifié pour le serveur proposé `127.0.0.1` et le premier port disponible `5434` sur cet hôte.
- Report source TED attesté, empreinte `b39d84fd9b027de099f46a88693170f970ce45bce95e262c09d700da39239ebc`.
