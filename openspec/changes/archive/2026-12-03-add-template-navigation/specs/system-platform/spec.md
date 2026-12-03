## MODIFIED Requirements

### Requirement: Navigation Web TanStack
L’interface applicative MUST être rendue par React/TypeScript et TanStack.
Le bandeau MUST proposer Accueil vers / avec contenu vide, puis les liens textuels Actions, Administration, Agents, DevOps, Modèles et Projets dans cet ordre. DevOps MUST pointer vers /devops. La page Projets MUST conserver le suivi existant.

#### Scenario: Retour à l’accueil
- **WHEN** le visiteur utilise le bouton Accueil du bandeau
- **THEN** / est affiché avec son contenu vide et le bandeau reste accessible

#### Scenario: Accès à DevOps
- **WHEN** l’utilisateur active DevOps depuis le bandeau
- **THEN** la page /devops s’ouvre et le lien DevOps indique la zone active

## ADDED Requirements

### Requirement: Espace Modèles
CAB MUST proposer Modèles vers `/templates` entre DevOps et Projets. La page MUST reprendre la disposition de Projets, avec une colonne gauche sans bouton d’ajout. La colonne MUST lister AGENTS.md, BUILD.md, CODING_RULES.md, DEVOPS.md, LICENSE, README.md, TECHNICAL.md et .gitignore dans cet ordre. Le menu horizontal MUST commencer par une Maison vers `/templates`.

#### Scenario: Accueil et navigation
- **WHEN** l’utilisateur ouvre `/templates`
- **THEN** la Maison est le seul lien horizontal
- **AND** les huit liens latéraux ouvrent leur fiche, y compris après un rechargement direct

#### Scenario: Fiches simples
- **WHEN** l’utilisateur ouvre BUILD.md, LICENSE, README.md ou TECHNICAL.md
- **THEN** la fiche conserve la colonne gauche, affiche le nom du fichier et le lien Maison

### Requirement: Consultation des modèles distribués
CAB MUST lire ses quatre modèles embarqués sur une liste fixe de fichiers. Les fiches MUST afficher les sections dans l’ordre du fichier, avec des onglets après la Maison et une lecture seule de la section sélectionnée.

#### Scenario: Rubriques Markdown
- **WHEN** l’utilisateur ouvre `/templates/agents.md`, `/templates/coding_rules.md` ou `/templates/devops.md`
- **THEN** les titres et sous-titres génèrent les groupes d’onglets avec la même hiérarchie que les prompts
- **AND** sélectionner un onglet affiche le texte de sa section

#### Scenario: Rubriques de gitignore
- **WHEN** l’utilisateur ouvre `/templates/.gitignore`
- **THEN** les titres des blocs de commentaires génèrent les onglets
- **AND** sélectionner une section affiche les motifs d’exclusion correspondants
