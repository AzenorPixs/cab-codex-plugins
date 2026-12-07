## ADDED Requirements

### Requirement: Réévaluation de l’état aux jalons du parcours

Les prompts du parcours MUST appliquer la réévaluation à la restitution ou
au jalon effectivement vérifié prévu par le protocole CAB. Ils MUST NOT
enregistrer une transition à partir d’une recommandation, d’un lot
intermédiaire ou d’une preuve absente.

#### Scenario: Conclusions de DOP ou DOPP
- **WHEN** le diagnostic est restitué
- **THEN** il indique le jalon déclaré, le jalon proposé et les preuves ou désaccords sans écrire la variable.

#### Scenario: Cadrage proposé et cadrage appliqué
- **WHEN** EDP restitue ses observations
- **THEN** il donne un avis sur le jalon constaté.
- **AND** après application et validation effectives dans le mandat documentaire, ce mandat MUST réévaluer la maturité réelle.

#### Scenario: Spécifications, réalisation, livraison et exploitation
- **WHEN** une fiche d’intention, un référentiel, les changes initiaux, le début de la réalisation, la première publication, l’exploitation ou le retrait sont vérifiés sur le périmètre du projet
- **THEN** la procédure responsable MUST réévaluer l’état à partir des preuves du jalon.
- **AND** son enregistrement requiert le mandat d’écriture correspondant.
