## ADDED Requirements

### Requirement: Sélection des forges actives pour la publication

CAB MUST limiter les nouveaux accès de publication Git et d’artefacts aux forges actives du projet et préserver les reçus historiques.

#### Scenario: Publication avec une forge désactivée

- **WHEN** CAB prépare une nouvelle publication et une forge distante est à 0
- **THEN** CAB MUST omettre cette forge des cibles sans effectuer de sonde distante sur cette forge.

#### Scenario: Désactivation après préparation

- **WHEN** une forge passe à 0 après la préparation de la publication ou avant la reprise d’une étape distante
- **THEN** CAB MUST empêcher tout nouvel effet et toute vérification distante sur cette forge à 0.
- **AND** les effets déjà émis MUST rester documentés avec leur état et leur reçu d’origine.
