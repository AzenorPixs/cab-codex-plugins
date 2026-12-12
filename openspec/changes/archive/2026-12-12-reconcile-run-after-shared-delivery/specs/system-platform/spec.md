## MODIFIED Requirements

### Requirement: Réconciliation d’un bail expiré après une publication confirmée

CAB MUST permettre de terminer le passage lorsque la publication du même RUN est confirmée et que les preuves du commit, des références et des écritures couvertes concordent. La réconciliation MUST conserver l’expiration, les reçus de publication et les empreintes, puis libérer les seules protections prouvées.

#### Scenario: Journal publié avant validation du passage
- **WHEN** le bail du journal a expiré et que le reçu, le commit et l’empreinte du contenu publié concordent
- **THEN** CAB constate l’écriture déjà publiée et autorise la validation du passage sans créer un autre commit ou répéter l’envoi

#### Scenario: Preuve de publication contradictoire
- **WHEN** le contenu publié ou les références divergent de la preuve attendue
- **THEN** CAB conserve les reçus et expose l’écart avant toute restitution fondée sur ces preuves

#### Scenario: Reprise après livraison intermédiaire

- **WHEN** la tête du projet a avancé par une livraison attestée après l’expiration du bail Changelog d’un autre RUN à version conservée
- **THEN** CAB MUST vérifier l’ancienne empreinte du brouillon, la référence livrée et la conservation des deux historiques
- **AND** CAB MUST conserver le reçu d’expiration et permettre au même RUN de reprendre sur la version attestée et une nouvelle tentative
- **AND** le RUN MUST requalifier ses preuves avant de valider le journal rapproché

#### Scenario: Requalifier un déploiement Web déjà reporté

- **WHEN** un RUN TED repris sur preuves présente une nouvelle génération Web servie par le consommateur déclaré
- **THEN** CAB MUST vérifier les fichiers sources reportés et reproduire en atelier une génération dont l’empreinte correspond au service actif
- **AND** CAB MUST contrôler cette génération par le témoin HTTP avant la requalification
- **AND** CAB MUST refuser toute preuve contradictoire sans réémettre le déploiement ni le retrait d’une archive
