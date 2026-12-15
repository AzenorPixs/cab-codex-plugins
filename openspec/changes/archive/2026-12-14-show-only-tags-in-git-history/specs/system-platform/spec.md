## MODIFIED Requirements

### Requirement: Consultation de l’historique des commits locaux

CAB MUST afficher l’historique Git du projet autorisé à raison de 25 commits maximum par page, avec une ligne par commit. Chaque ligne MUST présenter l’identifiant court, la date, l’auteur, les tags éventuels et le message. L’historique MUST offrir un filtre sur les informations affichées et une fenêtre de détail pour les commits accessibles depuis la branche du projet.

#### Scenario: Ouvrir et parcourir l’historique

- **WHEN** un utilisateur sélectionne le nombre de commits dans le bloc Git
- **THEN** CAB affiche la première page et permet de naviguer entre les pages disponibles
- **AND** CAB affiche la page courante et le nombre total de pages, permet d’atteindre le dernier commit et conserve le point de départ de la consultation
- **AND** le filtre affine l’ensemble de l’historique à la saisie et adapte la pagination
- **AND** l’identifiant ouvre le détail par-dessus l’historique du projet autorisé

### Requirement: Visibilité des branches privées dans l’historique Git

Dans la liste des commits, CAB MUST afficher exclusivement les tags Git comme décorations. CAB MUST masquer les branches, HEAD et les autres références, dont les références internes CAB. La consultation MUST préserver les références Git.

#### Scenario: Afficher un commit portant une branche privée CAB

- **WHEN** un commit porte des tags ainsi que des références de branche ou des références internes
- **THEN** CAB affiche seulement les tags dans la colonne de décoration avant le sujet
- **AND** CAB affiche le sujet suivi de ` | ` puis de l’identifiant du change lorsqu’un trailer `OpenSpec-Change` est présent

#### Scenario: Commit sans tag

- **WHEN** un commit ne porte aucun tag
- **THEN** CAB omet la colonne des décorations et son séparateur
- **AND** CAB conserve le sujet et l’identifiant de change disponible ainsi que la recherche par cet identifiant
