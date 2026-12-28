## Navigation et protection

- [x] 1.1 Partager la navigation des instances et supprimer la fiche par majeure.
- [x] 1.2 Afficher Instance(s) et les noms seuls. Afficher les données du cluster cab en lecture seule.
- [x] 1.3 Refuser côté moteur les mutations du cluster utilisé par CAB et vérifier la régression sur les autres clusters.
- [x] 1.4 Actualiser le README et les références de suivi.

## Validation finale

- [x] 2.1 Valider OpenSpec, le build Web, PostgreSQL isolé et la recette Chromium et Firefox.
- [x] 2.2 Vérifier le portail actif via TED et reporter les sources qualifiées.

## Sous-lots

Change sans code attribué. Les tâches 1.1 et 1.2 couvrent la navigation et la lecture, 1.3 la sécurité des écritures, 1.4 la documentation et 2.1 à 2.2 la validation et le report. Les preuves historiques sont référencées dans design.md.

## Preuves

- Chromium et Firefox à 390 et 1440 px sur le bundle servi. Reçu CAB 379006bb66a759591fb43beea51a4455dcaed85b103a5a70852882e6aedf63ad.
- 8 tests d’instances et 25 tests APT sur PostgreSQL isolé. Reçu CAB 0e8935cae9215929f4e73dd82857cf0afbd9d3c533fca60316ea2b56bce40497.
- OpenSpec strict, reçu CAB fe7a7c00f33a822a9a5c19835f078d0c0bb4a2ec64dec172b7ac31ca60b46466.
- CAB 4.30.5 activé. Génération TED da23f404b23628ff51aeefad0341545aaef9bf0f9ffd02b08497cbbbc5daa880 attestée et reportée. Le schéma PostgreSQL est conservé.
