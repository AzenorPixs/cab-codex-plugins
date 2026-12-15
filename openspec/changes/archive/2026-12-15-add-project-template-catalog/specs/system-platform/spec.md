## ADDED Requirements

### Requirement: Tableau du catalogue des modèles de projet

Sur `/templates`, CAB MUST présenter dans l’ordre du menu latéral les huit fiches dans un tableau avec les colonnes Nom, Révision, Version, Mots, Tokens, Horodatage et Actions. Le nom MUST ouvrir la fiche et rester sur une seule ligne dans une colonne ajustée au nom le plus large. Les quatre fiches simples MUST afficher un tiret pour leurs données indisponibles.

#### Scenario: Consulter la liste des modèles

- **WHEN** un utilisateur authentifié ouvre l’accueil des modèles
- **THEN** les huit noms ouvrent leurs routes existantes, dans l’ordre du menu
- **AND** la révision reprend la présentation des Prompts avec une empreinte complète au survol
- **AND** la version existante est affichée telle qu’elle est déclarée
- **AND** les mots et tokens estimés suivent les conventions des Mandats
- **AND** la dernière modification connue suit la présentation des Sessions

### Requirement: Édition depuis le catalogue de modèles

Pour chacun des quatre modèles éditables, CAB MUST afficher aux administrateurs deux actions sous forme d’icônes avec libellés accessibles, qui ouvrent chacune un overview depuis le tableau.

#### Scenario: Éditer les métadonnées

- **WHEN** un administrateur ouvre Éditer les métadonnées et enregistre une version valide
- **THEN** CAB enregistre la version dans le document sous forme de déclaration Markdown ou de commentaire pour `.gitignore`
- **AND** les autres métadonnées de l’overview restent consultables en lecture seule

#### Scenario: Éditer le document intégral

- **WHEN** un administrateur active Éditer dans le tableau
- **THEN** CAB ouvre l’éditeur du document intégral dans un overview
- **AND** les variables de publication existantes de `CODING_RULES.md` sont préservées

#### Scenario: Conflit de révision et accès en écriture

- **WHEN** une écriture administrative utilise une révision devenue obsolète
- **THEN** CAB refuse l’écriture et conserve le brouillon dans l’overview
- **AND** un compte authentifié sans droit d’administration ne voit pas ces actions et ne peut pas écrire par l’API

### Requirement: Projection PostgreSQL et diffusion Electric du catalogue des modèles

CAB MUST conserver les données du catalogue dans la table PostgreSQL des modèles et diffuser les seules colonnes destinées à l’affichage dans une projection PostgreSQL reconstruisible, alimentée dans la même transaction et publiée par un flux Electric authentifié. La migration MUST être additive et réversible, avec conservation du contenu et des personnalisations existants.

#### Scenario: Actualisation entre deux onglets

- **WHEN** un administrateur enregistre une version ou modifie le contenu
- **THEN** un autre onglet ouvert sur le catalogue reçoit sans rechargement la nouvelle révision, la version, les compteurs et l’horodatage correspondants
- **AND** le flux ne contient ni le contenu source ni les variables de publication

#### Scenario: Retour après alimentation du catalogue

- **WHEN** la migration est annulée après initialisation et mise à jour du catalogue
- **THEN** les données dérivées et leur publication sont retirées
- **AND** les documents et personnalisations de la version précédente restent exploitables
