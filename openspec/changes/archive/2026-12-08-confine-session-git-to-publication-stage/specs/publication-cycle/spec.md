## ADDED Requirements

### Requirement: Frontière Git de l’étape Publication

Pour les nouveaux RUN à douze étapes, CAB MUST réserver l’indexation de livraison des fichiers de session, le commit et la publication à l’étape 11. Aux étapes de travail, CAB MUST conserver les preuves d’écriture et de qualification. L’archivage MUST précéder la sélection des chemins finaux à indexer. La Clôture MUST conserver les rapports de ce RUN localement. Les RUN déjà ouverts conservent leur profil enregistré.

#### Scenario: Nouveau change déplacé pendant l’archivage
- **WHEN** les fichiers d’un change neuf sont écrits, qualifiés puis archivés à l’étape 9
- **THEN** CAB MUST refuser l’indexation de livraison avant l’étape 11 et exposer les chemins finaux qualifiés.
- **AND** la publication MUST attendre que ces chemins soient indexés et vérifiés.

#### Scenario: Demande anticipée de commit ou de publication
- **WHEN** un effet Git de session est demandé avant ou après le passage actif de Publication
- **THEN** CAB MUST refuser son admission et conserver les preuves existantes.
