## ADDED Requirements

### Requirement: Qualification TED mixte sans migration PostgreSQL

CAB MUST permettre à un plan TED approuvé de qualifier conjointement le Web et le runtime Python sous un schéma PostgreSQL identique. Ce plan MUST exiger les mêmes protections de cible, de provenance, de réservation, de recette, de revue et de report que le parcours mixte avec migration.

#### Scenario: Appliquer une révision Web et Python sous schéma stable

- **GIVEN** le plan approuvé référence les fichiers de la révision et déclare une migration absente et des opérations vides
- **WHEN** la révision Web et Python est appliquée
- **THEN** CAB MUST attester le changement de runtime et le maintien de la même empreinte PostgreSQL, sans modifier la base pour la bascule
- **AND** CAB MUST vérifier ces empreintes avec les ressources Web et les essais sur le consommateur actif avant le report

#### Scenario: Restaurer après un échec connu

- **WHEN** l’opération sans migration doit être restaurée
- **THEN** CAB MUST prouver le retour au Web et au runtime initiaux ainsi que la stabilité du schéma
- **AND** CAB MUST conserver la protection si un effet reste indéterminé ou si une empreinte diverge

#### Scenario: Refuser un plan contradictoire

- **WHEN** un plan sans migration contient un fichier de migration, déclare une opération PostgreSQL ou ne change pas le runtime attendu
- **THEN** CAB MUST le refuser avant la bascule
