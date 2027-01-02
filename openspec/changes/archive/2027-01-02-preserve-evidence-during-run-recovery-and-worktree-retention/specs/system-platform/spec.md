## MODIFIED Requirements

### Requirement: Reprise du RUN d’origine après livraison par sa reprise

CAB MUST permettre de rouvrir le RUN d’origine à son étape d’arrêt lorsqu’une livraison liée couvre le change ou une révision qualifiée à l’identique. CAB MUST préserver le reçu du blocage et contrôler le projet, le SID, le change, les sources et les effets inachevés. Le RUN d’origine MUST accomplir et valider successivement les passages restants.

#### Scenario: Reprise à l’implémentation

- **WHEN** la reprise liée a valablement livré un change dont le RUN d’origine s’est arrêté à l’étape 6
- **THEN** CAB réouvre l’étape 6 du RUN d’origine et vérifie les sources récupérées
- **AND** le RUN d’origine produit ses contrôles, sa revue et ses validations avant sa clôture

#### Scenario: Preuves divergentes

- **WHEN** la livraison, le reçu lié, le périmètre ou les sources ne correspondent pas
- **THEN** CAB refuse la reprise et indique la preuve à réconcilier

#### Scenario: Réouverture après expiration documentée
- **WHEN** la vérification couvre tous les chemins des anciennes réservations expirées et qu’aucun effet ne les protège
- **THEN** CAB MUST rouvrir le passage sans nouvelle écriture et conserver les constats d’expiration.

#### Scenario: Révision qualifiée couverte par une livraison du projet
- **WHEN** le RUN d’origine est arrêté à Publication et qu’une livraison liée atteste la même révision qualifiée et les artefacts attendus
- **THEN** CAB MUST lui permettre de contrôler cette livraison et de valider ses étapes restantes sur ses propres preuves.

#### Scenario: Installation existante attestée

- **WHEN** la livraison liée est scellée et le reçu CABU existant atteste le même propriétaire, la version et l’empreinte du paquet vérifié
- **THEN** CAB MUST pouvoir reconnaître cette installation en conservant le reçu d’origine
- **AND** un reçu incompatible, antérieur à la vérification ou dont le rapprochement est ambigu MUST empêcher la reprise

#### Scenario: Atelier refusé avant dispatch et worktree transféré

- **WHEN** l'atelier n'a émis aucun effet et les écritures concordent avec la livraison
- **THEN** CAB MUST pouvoir canoniser les alias dans le même RUN et conserver les reçus refusés
- **AND** un transfert de worktree prouvé MUST rester rattaché à son bénéficiaire et être cité par la reprise
