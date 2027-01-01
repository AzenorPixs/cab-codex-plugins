## ADDED Requirements

### Requirement: Archivage d’une session de sonde sur dossier documentaire vérifié

CAB SHALL rendre une session de sonde clôturée archivable après vérification des tâches OpenSpec et du reçu documentaire rattachés au même RUN.

#### Scenario: Archivage admissible

- **GIVEN** le RUN possède un reçu documentaire concordant avec une archive OpenSpec complète
- **WHEN** CAB évalue puis applique l’archivage de la session sur le même reçu
- **THEN** CAB conserve le RUN, le SID, la clôture et les événements de la sonde, et expose un reçu d’archivage

#### Scenario: Dossier absent ou divergent

- **WHEN** le dossier ou la preuve de ses tâches manque ou diverge
- **THEN** CAB garde l’archivage protégé même si le cycle de la sonde est complété
