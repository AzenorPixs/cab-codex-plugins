## MODIFIED Requirements

### Requirement: Initialisation Git du projet
L’état Git MUST être conservé dans les données du projet et projeté via Electric :
1 si le dépôt est initialisé, 0 si `.git` est absent ou si son répertoire est
confirmé vide. CAB MUST réconcilier cet état lors des rafraîchissements Git, y
compris en arrière-plan. Un bouton MUST permettre l’initialisation uniquement
lorsque l’état conservé vaut 0. CAB MUST vérifier à nouveau l’état du disque
avant d’initialiser et MUST conserver la dernière valeur connue si l’état réel
est indéterminé.

#### Scenario: Dépôt non initialisé
- **WHEN** l’état conservé vaut 0
- **THEN** le bouton « Initialiser Git » est affiché dans le bloc Git.

#### Scenario: Purge laissant le répertoire Git vide
- **WHEN** un rafraîchissement constate qu’un répertoire `.git` est devenu vide
- **THEN** CAB publie l’état 0 et le bouton réapparaît sur la page Forges ouverte.
- **AND** si un administrateur clique sur le bouton et que `.git` est toujours vide, CAB initialise le dépôt, publie l’état 1 et retire le bouton.

#### Scenario: Dépôt Git invalide ou illisible
- **WHEN** Git ne reconnaît pas le dépôt et CAB ne peut pas établir que `.git` est absent ou vide
- **THEN** CAB conserve la dernière valeur connue et refuse l’initialisation.
