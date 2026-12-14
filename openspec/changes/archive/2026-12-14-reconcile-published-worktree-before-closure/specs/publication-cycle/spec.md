## MODIFIED Requirements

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

#### Scenario: Application bornée à la livraison

- **WHEN** seuls certains chemins du projet appartiennent à la livraison GIT ou CICD
- **THEN** CAB MUST appliquer chaque ajout, modification ou suppression admissible dans la copie principale sans modifier l’index commun, les changements extra-RUN ni les rapports gérés par CAB
- **AND** le reçu MUST distinguer les chemins déjà concordants, appliqués et en conflit

#### Scenario: Validation de Publication après report

- **WHEN** CAB vérifie le passage de Publication d’un RUN GIT ou CICD qui dispose d’un commit attesté
- **THEN** il MUST vérifier la restitution des chemins source attribués au RUN avant d’autoriser la Clôture
- **AND** une tête publiée ultérieure peut être utilisée uniquement sur preuve de concordance des entrées concernées
