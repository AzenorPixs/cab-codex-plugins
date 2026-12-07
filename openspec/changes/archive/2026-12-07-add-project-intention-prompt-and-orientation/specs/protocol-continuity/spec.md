## ADDED Requirements

### Requirement: Frontière initiale entre livraison et exploitation du projet

Le passage initial à `operational` MUST s’appuyer sur l’usage effectif sur
une cible prévue et sur l’archivage des changes du périmètre livré. CAB MUST
NOT annuler le jalon déjà établi à l’ouverture d’un change d’évolution ultérieur.

#### Scenario: Projet en exploitation et évolution ultérieure
- **GIVEN** une première version exploitée et tous ses changes archivés
- **WHEN** un change d’une nouvelle évolution est ouvert
- **THEN** le projet demeure `operational` tant que l’exploitation reste établie.
