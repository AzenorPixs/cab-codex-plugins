## ADDED Requirements

### Requirement: Variables de publication du modèle CODING_RULES.md

La fiche CODING_RULES.md MUST réserver la moitié de la hauteur utile du panneau Markdown de section et permettre son défilement vertical en cas de débordement. Elle MUST afficher le libellé « Variables de publication » à gauche et une liste éditable à droite dans les sections Bash, HTML et CSS, JavaScript, PostgreSQL et Python. L’édition MUST rester réservée aux administrateurs.

#### Scenario: Consulter une section de langage

- **WHEN** un utilisateur ouvre une section de langage de CODING_RULES.md
- **THEN** le panneau garde le titre Markdown source et affiche un ascenseur vertical si le contenu dépasse
- **AND** le champ de publication affiche les valeurs de cette section, initialement Bash, CSS,HTML, JavaScript,TypeScript, PostgreSQL et Python pour leurs sections respectives
- **AND** la vue d’édition du document intégral reste accessible.

#### Scenario: Enregistrer les variables

- **WHEN** un administrateur saisit les variables de publication séparées par des virgules et enregistre le modèle
- **THEN** CAB enregistre les listes et le Markdown dans la même transaction PostgreSQL sur la ligne de CODING_RULES.md
- **AND** les valeurs saisies, y compris une liste vidée, restent disponibles au rechargement
- **AND** en l’absence de ligne, le premier enregistrement reprend le Markdown personnalisé déjà visible.

#### Scenario: Révision concurrente ou écriture non autorisée

- **WHEN** une écriture est demandée avec une révision périmée ou sans droit d’administration
- **THEN** CAB refuse la requête sans modifier le modèle
- **AND** l’éditeur conserve le brouillon en cas de conflit.
