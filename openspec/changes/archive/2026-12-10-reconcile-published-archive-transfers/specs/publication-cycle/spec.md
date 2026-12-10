## ADDED Requirements

### Requirement: Projection protégée des transferts Git publiés

CAB MUST vérifier les chemins du delta publié avant de les reporter.
Le report MUST utiliser un index de projection temporaire compatible avec
les préimages observées et préserver l’index partagé et les fichiers étrangers.

#### Scenario: Reprise avec des fichiers déjà appliqués

- **WHEN** les chemins du delta correspondent à la base ou au contenu publié
- **THEN** CAB MUST appliquer le reste du delta et vérifier le résultat.

#### Scenario: Divergence locale

- **WHEN** un chemin du delta contient une modification locale incompatible
- **THEN** CAB MUST conserver la protection et signaler le chemin concerné.
