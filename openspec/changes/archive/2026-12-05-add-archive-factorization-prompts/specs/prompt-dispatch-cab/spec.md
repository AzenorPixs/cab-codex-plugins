## ADDED Requirements

### Requirement: Factorisation contrôlée d’archives OpenSpec
FCM et FCMP MUST inventorier tout le référentiel applicable et proposer des regroupements par périmètre avec une correspondance des exigences, tâches, preuves et contributions statistiques. Un change dédié MUST permettre la reprise de lots de factorisation. Chaque change de remplacement MUST être ouvert, passer les douze étapes de son propre RUN et disposer du rapport SGS vérifié avant tout retrait.

#### Scenario: Nouveau change de remplacement
- **WHEN** un remplacement est approuvé
- **THEN** il entre dans son propre RUN et clôture avec son rapport SGS

### Requirement: Retrait après clôture des remplacements
Les chemins exacts MUST être approuvés par le développeur avant retrait par la procédure CAB à l’étape 10 du RUN autorisé. Les essais MUST écrire exclusivement dans l’atelier sous /tmp et être nettoyés à l’étape 10.

#### Scenario: Un remplacement ou une reprise est incomplet
- **WHEN** une exigence, une tâche, une preuve, un rapport SGS de remplacement ou une validation manque
- **THEN** le prompt maintient l’archive et explique le point à résoudre

### Requirement: Orientation vers la factorisation OpenSpec
DOP et DOPP MUST évaluer rapidement la pertinence d’un regroupement à partir du référentiel OpenSpec. DOP et GSCM MUST orienter vers FCM si le diagnostic le justifie. DOPP et GSCMP MUST alors orienter vers FCMP.

#### Scenario: Le diagnostic relève des archives qui se chevauchent
- **WHEN** le diagnostic trouve des recouvrements plausibles ou plusieurs archives portant une même capacité
- **THEN** il explique l’indice et recommande le prompt du mode applicable sans le déclencher
