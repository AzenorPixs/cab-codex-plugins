## MODIFIED Requirements

### Requirement: Factorisation contrôlée d’archives OpenSpec
FCM et FCMP MUST inventorier le référentiel et justifier les regroupements. La correspondance MUST couvrir exigences, tâches, preuves et contributions SGS. Un change dédié MUST tracer les lots et leur reprise. Chaque remplacement MUST passer les douze étapes de son RUN et fournir un rapport SGS vérifié. Les preuves utiles et leurs références MUST être conservées avant le retrait.

#### Scenario: Nouveau change de remplacement
- **WHEN** un remplacement est approuvé
- **THEN** il entre dans son propre RUN et clôture avec son rapport SGS

### Requirement: Retrait après clôture des remplacements
Les chemins exacts MUST être approuvés par le développeur avant retrait par la procédure CAB à l’étape 10 du RUN autorisé. Les essais MUST écrire exclusivement dans l’atelier sous /tmp et être nettoyés à l’étape 10.

#### Scenario: Un remplacement ou une reprise est incomplet
- **WHEN** une exigence, une tâche, une preuve, un rapport SGS de remplacement ou une validation manque
- **THEN** le prompt maintient l’archive et explique le point à résoudre

#### Scenario: Une référence ou une preuve de provenance reste à traiter
- **WHEN** la couverture des tâches et les rapports SGS sont confirmés mais qu’une référence ou une preuve de provenance n’est pas encore vérifiée
- **THEN** FCM et FCMP MUST indiquer le point restant à traiter et conserver l’archive.
