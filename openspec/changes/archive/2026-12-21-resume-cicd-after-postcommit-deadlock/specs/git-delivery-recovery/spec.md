## ADDED Requirements

### Requirement: Reprise d’une livraison CICD interrompue après commit

CAB MUST admettre la reprise du même reçu CICD de portée change après un interblocage postcommit attesté et avant tout dispatch aval. CAB MUST réutiliser le commit et le tag attestés.

#### Scenario: Interblocage avant les envois

- **WHEN** le commit, le tag, l’index et la version projet concordent avec les preuves locales, que le worker a consigné un SQLSTATE 40P01 sur le même plan et qu’aucune étape aval ni réservation aval n’a été émise
- **THEN** CAB vérifie les références des forges et prépare la reprise sur le reçu d’origine
- **AND** un même identifiant de reprise retrouve le reçu existant sans rejouer le commit

#### Scenario: Prouver l’absence d’effet aval

- **WHEN** une référence a divergé, une réservation aval a existé ou les preuves d’interruption sont incomplètes
- **THEN** CAB refuse la reprise et conserve l’état précédemment attesté
