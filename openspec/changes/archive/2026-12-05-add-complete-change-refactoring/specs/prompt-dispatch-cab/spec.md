## ADDED Requirements

### Requirement: Invocation ciblée de RCF et RCFP
RCF et RCFP MUST désigner un seul change et la révision active du prompt. Les deux modes MUST suivre un RUN complet sous NV. DOP et DOPP MUST proposer le mode correspondant lorsque les validations existantes ne suffisent plus, avec accord explicite avant tout transfert.

#### Scenario: Rapport manquant seul
- **WHEN** un rapport peut être récupéré depuis des preuves valides
- **THEN** le diagnostic oriente vers SGS

#### Scenario: Reprise complète justifiée
- **WHEN** des anomalies vérifiées imposent de revalider le change
- **THEN** le diagnostic propose RCF ou RCFP avec l’identifiant exact, les preuves et les limites
