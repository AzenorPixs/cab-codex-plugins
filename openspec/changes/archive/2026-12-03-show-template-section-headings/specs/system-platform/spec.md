## MODIFIED Requirements

### Requirement: Consultation des modèles distribués
CAB MUST lire ses quatre modèles embarqués sur une liste fixe de fichiers. Les fiches MUST afficher les sections dans l’ordre du fichier, avec des onglets après la Maison et une lecture seule de la section sélectionnée.

#### Scenario: Rubriques Markdown
- **WHEN** l’utilisateur ouvre `/templates/agents.md`, `/templates/coding_rules.md` ou `/templates/devops.md`
- **THEN** les titres et sous-titres génèrent les groupes d’onglets avec la même hiérarchie que les prompts
- **AND** le panneau en lecture seule commence par la ligne de titre Markdown source, suivie du texte propre à la section sélectionnée, à chaque profondeur

#### Scenario: Rubriques de gitignore
- **WHEN** l’utilisateur ouvre `/templates/.gitignore`
- **THEN** les titres des blocs de commentaires génèrent les onglets
- **AND** le panneau en lecture seule affiche le bloc de commentaires du titre source, suivi des motifs d’exclusion correspondants
