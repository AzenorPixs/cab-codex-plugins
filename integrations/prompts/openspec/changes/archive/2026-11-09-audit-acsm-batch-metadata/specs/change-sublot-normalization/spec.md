## ADDED Requirements

### Requirement: Audit ciblé des références de lot

Lors d’un audit ciblé, ACSM/ACSMP MUST comparer les codes de lot et sous-lots
du change à `DEVELOPMENT_MAP.md`, au `BATCH_CODES.md` exploitable, aux
artefacts OpenSpec et à la convention ACL. Ils MUST distinguer codes attestés,
non attribués ou ambigus et déterminer si des sous-lots sont requis au
périmètre. La carte et le registre MUST rester subordonnés aux spécifications
et preuves.

#### Scenario: Audit d’un change actif

- **WHEN** ACSM/ACSMP audite un change actif
- **THEN** il confronte les références de lot et sous-lots pertinentes aux sources disponibles et rapporte les écarts.

#### Scenario: Code non attribué ou sous-lot non requis

- **WHEN** le change n’a pas de code attesté ou qu’aucune unité de sous-lot n’est nécessaire
- **THEN** l’analyse signale l’attribution en attente ou le caractère non applicable, sans inventer de code ni déclarer un défaut.

### Requirement: Lecture seule et préservation des archives dans l’audit

L’audit ACSM/ACSMP MUST rester en lecture seule et MUST NOT allouer ou corriger
un code, normaliser des sous-lots, modifier des fichiers ou lancer ACL.

#### Scenario: Audit d’un change archivé

- **WHEN** ACSM/ACSMP audite un change archivé
- **THEN** il rapporte les correspondances et écarts avec leur portée historique, sans rouvrir le change ni requalifier ses preuves.
