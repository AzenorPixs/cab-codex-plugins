## ADDED Requirements

### Requirement: Ajout des prompts de nettoyage au catalogue installé

NCP et NCPP MUST figurer dans l’index distribué. CAB MUST ajouter les
deux entrées et leurs documents aux catalogues déjà initialisés en
préservant les entrées, l’ordre relatif et les états locaux.

#### Scenario: Mise à jour d’un catalogue existant

- **WHEN** CAB projette un catalogue initialisé avant la distribution des nouveaux prompts
- **THEN** CAB MUST publier les entrées manquantes sans réactiver une entrée supprimée ni écraser un document local divergent
