## ADDED Requirements

### Requirement: Licences du projet

CAB MUST permettre à un administrateur de sélectionner plusieurs identifiants du catalogue PostgreSQL `licence` dans le champ `PROJECT_LICENCE`. CAB MUST afficher les licences effectives dans la dernière ligne du bloc Configuration, après l’État, et rendre chaque licence activable au clavier et à la souris.

#### Scenario: Modifier les licences du projet

- **WHEN** un administrateur ouvre l’overview d’édition du bloc Configuration
- **THEN** le champ `PROJECT_LICENCE` présente toutes les licences du catalogue, y compris les licences sans catégorie
- **AND** il partage la ligne de `PROJECT_PATH` lorsque la largeur permet deux colonnes
- **AND** CAB MUST enregistrer les identifiants explicites comme une liste séparée par des virgules dans `project.env` et synchroniser les métadonnées publiques
- **AND** CAB MUST refuser un choix inconnu avant toute écriture du fichier.

#### Scenario: Appliquer la préférence globale

- **WHEN** `PROJECT_LICENCE` est absente ou vide
- **THEN** CAB MUST afficher la valeur courante de la préférence globale administrée
- **AND** la lecture MUST préserver la configuration du projet.

#### Scenario: Consulter la licence depuis le bloc Projet

- **WHEN** un lecteur du projet active une licence dans la colonne de droite du bloc Configuration
- **THEN** CAB MUST ouvrir son texte intégral dans l’overview pleine page du catalogue
- **AND** CAB MUST rendre le focus à la licence activée à la fermeture.
