## ADDED Requirements

### Requirement: Association des commits Git aux changes OpenSpec

CAB MUST enregistrer l’identifiant stable du change dans un trailer Git `OpenSpec-Change` pour chaque nouveau commit CAB associé à un change. Le sujet et les règles de tag MUST conserver leur comportement. L’historique local MUST afficher le change après le sujet et permettre sa recherche par identifiant.

#### Scenario: Commit de session associé

- **WHEN** CAB crée un commit de session avec ou sans tag pour un change rattaché, quel que soit le prompt, le mandat ou l’état d’archivage
- **THEN** le commit porte l’identifiant OpenSpec du change rattaché et conserve son sujet.

#### Scenario: Commit manuel associé

- **WHEN** le développeur choisit un change du projet dans le formulaire CAB de commit local
- **THEN** le commit porte l’identifiant choisi et conserve le sujet sélectionné selon les règles de commit local.

#### Scenario: Commit sans association

- **WHEN** CAB crée un commit sans change rattaché ou l’historique lit un commit sans trailer OpenSpec
- **THEN** aucun identifiant de change n’est ajouté à la ligne de ce commit.

#### Scenario: Recherche dans l’historique

- **WHEN** le développeur filtre l’historique par identifiant de change
- **THEN** les commits portant cet identifiant peuvent être retrouvés.
