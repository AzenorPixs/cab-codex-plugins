## ADDED Requirements

### Requirement: Reprise du RUN d’origine après livraison par sa reprise

CAB MUST permettre de rouvrir le RUN d’origine à son étape d’arrêt lorsque sa reprise liée a livré le même change. CAB MUST préserver le reçu du blocage et contrôler le projet, le SID, le change, les sources et les effets inachevés. Le RUN d’origine MUST accomplir et valider successivement les passages restants.

#### Scenario: Reprise à l’implémentation

- **WHEN** la reprise liée a valablement livré un change dont le RUN d’origine s’est arrêté à l’étape 6
- **THEN** CAB réouvre l’étape 6 du RUN d’origine et vérifie les sources récupérées
- **AND** le RUN d’origine produit ses contrôles, sa revue et ses validations avant sa clôture

#### Scenario: Preuves divergentes

- **WHEN** la livraison, le reçu lié, le change ou les sources ne correspondent pas
- **THEN** CAB refuse la reprise et indique la preuve à réconcilier

### Requirement: Publication déjà effectuée dans un cycle repris

À l’étape Publication d’un RUN repris, CAB MUST vérifier et rattacher le reçu de la livraison liée. CAB MUST tracer le RUN qui a produit le reçu et conserver la révision de cette livraison séparément de la révision requalifiée. Le RUN d’origine MUST obtenir son propre reçu de clôture. La reprise MUST préserver les références publiées et le reçu d’installation existant.

#### Scenario: Livraison existante réutilisée

- **WHEN** le RUN d’origine atteint Publication après ses nouvelles validations
- **THEN** CAB atteste la provenance de la livraison liée sans produire de nouveau commit, tag, paquet ou reçu d’installation
- **AND** CAB clôture le RUN d’origine après la validation de son étape 12
