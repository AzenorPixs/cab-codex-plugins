## ADDED Requirements

### Requirement: Utilisation des faits de progression par DOP, DOPP et EDP

DOP et DOPP MUST restituer en lecture seule le jalon déclaré, les compteurs
observés et une progression prouvée éventuelle. EDP MUST donner un avis sur la
maturité et prévoir la réévaluation après application du cadrage validé. Le
diagnostic MUST NOT réexaminer les jalons inférieurs sans demande explicite.

#### Scenario: Révision documentaire après la première publication
- **GIVEN** un projet ayant déjà atteint `operational`
- **WHEN** DOP ou EDP examine une nouvelle évolution
- **THEN** l’observation des changes et du cadrage conserve le jalon déjà atteint.
