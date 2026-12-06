## MODIFIED Requirements

### Requirement: Consultation des modèles distribués
CAB MUST lire ses quatre modèles embarqués sur une liste fixe de fichiers. Les fiches MUST afficher les sections dans l’ordre du fichier, avec des onglets après la Maison. Les administrateurs MUST pouvoir éditer chaque section et enregistrer avec « Enregistrer le Modèle ». Le bouton « Ouvrir <Nom du Modèle> » MUST ouvrir le document complet, y compris les modifications de sections en cours, dans une vue éditable par les administrateurs.

#### Scenario: Rubriques Markdown
- **WHEN** l’utilisateur ouvre `/templates/agents.md`, `/templates/coding_rules.md` ou `/templates/devops.md`
- **THEN** les titres et sous-titres génèrent les groupes d’onglets avec la même hiérarchie que les prompts
- **AND** le panneau commence par la ligne de titre Markdown source, suivie du texte propre à la section sélectionnée, à chaque profondeur

#### Scenario: Rubriques de gitignore
- **WHEN** l’utilisateur ouvre `/templates/.gitignore`
- **THEN** les titres des blocs de commentaires génèrent les onglets
- **AND** le panneau affiche le bloc de commentaires du titre source, suivi des motifs d’exclusion correspondants

#### Scenario: Enregistrer un exemple de projet
- **WHEN** un administrateur enregistre une modification depuis les sections ou la vue intégrale
- **THEN** CAB enregistre le document complet dans son état persistant et le sert au prochain chargement
- **AND** les autres sections sans modification et le modèle d’origine du paquet restent intacts

#### Scenario: Révision concurrente
- **WHEN** un administrateur enregistre à partir d’une empreinte qui ne correspond plus au modèle courant
- **THEN** CAB refuse l’écriture et l’éditeur conserve le brouillon

#### Scenario: Droits sur les modèles
- **WHEN** un acteur authentifié sans droit d’administration demande une écriture
- **THEN** CAB refuse la requête et conserve le modèle courant
