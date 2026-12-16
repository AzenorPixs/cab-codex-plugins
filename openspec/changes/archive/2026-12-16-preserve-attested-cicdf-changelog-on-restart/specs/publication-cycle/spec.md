## MODIFIED Requirements

### Requirement: Reprise CICDF après une préparation de version manquante

CAB MUST vérifier au prévol la préparation exigée par le plan de livraison et revérifier sa validité dans le worker.

#### Scenario: Préparation manquante à l’admission

- **WHEN** la livraison requiert une préparation de la version cible et que son reçu manque
- **THEN** CAB MUST refuser l’admission avant création d’une livraison

#### Scenario: Échec certain de la version avant tout effet

- **WHEN** un reçu CICDF a échoué au contrôle de la préparation, que les étapes suivantes sont vierges et que la préparation correspond désormais à la cible
- **THEN** CAB MUST présenter en lecture seule les preuves du reçu, du premier effet absent, du HEAD, de l’index, de la version, des références distantes et de la qualification
- **AND** CAB MUST revérifier ces preuves sous verrou à partir de l’empreinte et autoriser la reprise sur le même reçu en conservant l’échec original
- **AND** une répétition du même identifiant MUST restituer le reçu de l’application déjà effectuée

#### Scenario: Préparation tardive modifiant les sources

- **WHEN** la préparation modifie la révision qualifiée ou les chemins de version
- **THEN** CAB MUST demander la requalification avant d’admettre la reprise de la publication
- **AND** CAB MUST refuser la reprise en présence d’une divergence non attestée ou d’un effet aval.

#### Scenario: Comparer le plan Git historique après préparation tardive

- **WHEN** la préparation tardive ne change ni les fichiers ni la révision qualifiée et que les deux plans utilisent des options historiques distinctes
- **THEN** CAB MUST reproduire séparément l’empreinte à l’admission et celle du plan du reçu avec les règles du profil enregistré
- **AND** CAB MUST conserver ses contrôles de références, d’index, de qualification et d’absence d’effet avant de réadmettre le même reçu
- **AND** l’admission et le worker MUST appliquer les mêmes options pour les nouvelles livraisons.

#### Scenario: Rafraîchissement du cache de stat de l’index privé

- **WHEN** la reprise après préparation tardive intacte observe l’empreinte privée exacte du plan du reçu, mais une empreinte brute historique différente à l’admission
- **THEN** CAB MUST vérifier que l’index courant correspond à la référence de conservation et reproduire intégralement les plans du reçu et de l’admission en réutilisant l’empreinte brute historique pour ce seul calcul
- **AND** CAB MUST conserver l’empreinte brute observée dans la preuve et refuser un écart de l’index partagé, des entrées, de la référence de conservation, de la qualification, des paramètres ou des références de publication
- **AND** les vérifications de lecture du changelog MUST éviter un rafraîchissement implicite de l’index privé.

#### Scenario: Réouverture après réconciliation sans effet et changelog attesté

- **WHEN** la réconciliation sans effet du reçu prescrit la réouverture de la publication et que le changelog de la tentative réconciliée est attesté
- **THEN** CAB MUST reprendre le même reçu avec son changelog qualifié si la version, le plan, la qualification, l’index, le journal et les références concordent
- **AND** CAB MUST conserver la preuve du changelog sans demander une réservation d’écriture
- **AND** une divergence MUST produire un refus explicite avant tout nouvel effet.

#### Scenario: Provenance d’une archive sans RUN créateur de l’index

- **WHEN** CAB envisage d’attribuer un fichier archivé à un index dont le RUN initial a été retiré
- **THEN** CAB MUST refuser l’attribution lorsque la provenance applicable ne peut plus être vérifiée et produire un diagnostic de provenance.
