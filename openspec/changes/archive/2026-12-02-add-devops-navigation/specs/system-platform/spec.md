## MODIFIED Requirements

### Requirement: Navigation Web TanStack
L’interface applicative MUST être rendue par React/TypeScript et TanStack.
Le bandeau MUST proposer Accueil vers / avec contenu vide, puis les liens textuels Actions, Administration, Agents, DevOps et Projets dans cet ordre. DevOps MUST pointer vers /devops. La page Projets MUST conserver le suivi existant.

#### Scenario: Retour à l’accueil
- **WHEN** le visiteur utilise le bouton Accueil du bandeau
- **THEN** / est affiché avec son contenu vide et le bandeau reste accessible

#### Scenario: Accès à DevOps
- **WHEN** l’utilisateur active DevOps depuis le bandeau
- **THEN** la page /devops s’ouvre et le lien DevOps indique la zone active

## ADDED Requirements

### Requirement: Espace DevOps
L’espace DevOps MUST reprendre la disposition de Projets, avec une colonne gauche sans bouton d’ajout et un menu horizontal. Sa colonne gauche MUST proposer Base de Données, Docker, Frameworks, Langages et Tests, dans cet ordre et avec un lien par rubrique. Le menu horizontal MUST commencer par une icône Maison accessible qui ouvre /devops. Sur /devops, la Maison MUST être l’unique entrée horizontale.

#### Scenario: Accueil DevOps
- **WHEN** l’utilisateur ouvre /devops
- **THEN** la colonne affiche les cinq rubriques sans bouton d’ajout et le menu horizontal affiche uniquement la Maison

#### Scenario: Langages et retour
- **WHEN** l’utilisateur active Langages ou ouvre directement /devops/languages
- **THEN** la colonne conserve les mêmes entrées et le menu horizontal affiche Maison, Go, Java, Node, Python, Rust dans cet ordre
- **AND** chaque langage ouvre sa sous-page avec le même menu horizontal et la même colonne
- **AND** la Maison ramène à /devops

#### Scenario: Navigation par rubrique
- **WHEN** l’utilisateur active Base de Données, Docker, Frameworks ou Tests
- **THEN** la rubrique correspondante s’ouvre et conserve la même colonne et le lien Maison
