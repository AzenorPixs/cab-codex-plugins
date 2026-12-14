## ADDED Requirements

### Requirement: Apparence de l’accueil Agents

L’accueil `/agents` MUST présenter le menu latéral « Agents » et trois cartes dans l’ordre Codex, Codex CLI, OpenCode. La grille MUST s’adapter à la largeur disponible. Les noms et les indicateurs visuels d’installation, d’activité et de connexion MCP MUST refléter les états observés.

#### Scenario: Accueil dépourvu de titre de corps redondant

- **WHEN** la route `/agents` est affichée
- **THEN** le corps de page MUST commencer par les cartes après la navigation Agents, sans titre principal « Agents »
- **AND** le menu latéral MUST afficher son intitulé « Agents » et les trois accès aux fiches.

#### Scenario: Cartes synthétiques et responsive

- **WHEN** l’accueil présente les agents à une largeur de bureau ou de mobile
- **THEN** chaque carte MUST garder le nom, les versions et les états disponibles, avec le nom en vert si l’agent est installé et en rouge sinon
- **AND** les cartes MUST s’adapter à leur conteneur et réserver les lignes « Binaire », « Connecteur MCP » et « Configurations MCP » aux fiches individuelles.

#### Scenario: Titres des autres vues Agents

- **WHEN** une fiche individuelle ou la vue Administration Agents est affichée
- **THEN** son titre de corps MUST rester visible, avec le nom de l’agent pour une fiche et « Agents » pour la vue Administration.

## MODIFIED Requirements

### Requirement: Catalogue et navigation des agents
La page /agents MUST alimenter les fiches et le menu latéral avec les agents déclarés dans la table PostgreSQL `agents`. Leur présentation suit l’exigence « Apparence de l’accueil Agents ». Les liens /agents/codex, /agents/codex-cli et /agents/opencode MUST afficher chacun la fiche correspondante sans recharger le document. Les états de processus, versions et connexions MUST rester issus des observations courantes et les secrets MUST NOT être stockés dans ce catalogue.

#### Scenario: Accueil des agents
- **WHEN** la page `/agents` est ouverte
- **THEN** les trois entrées du catalogue sont disponibles dans le menu et leurs états observés alimentent les cartes prévues par l’exigence « Apparence de l’accueil Agents ».

#### Scenario: Sélection d'un agent
- **WHEN** un administrateur sélectionne un agent dans la colonne
- **THEN** sa fiche, son nom comme titre principal et une barre de navigation avec un lien vers /agents sont affichés ; les autres agents restent accessibles dans le menu.

#### Scenario: Organisation d'une fiche agent
- **WHEN** une fiche agent est ouverte
- **THEN** les informations générales, les utilisateurs liés, les configurations MCP, la configuration générale et la configuration des plugins sont présentés dans cinq blocs distincts, adaptés à la largeur disponible.
