## MODIFIED Requirements

### Requirement: Consultation des modèles distribués
CAB MUST lire les modèles du dossier distribué et le document DEVOPS.md généré. Les fiches MUST afficher les sections dans l’ordre du fichier, avec des onglets après la Maison. Pour les modèles éditables, les administrateurs MUST pouvoir éditer chaque section et enregistrer avec « Enregistrer le Modèle ». Le bouton « Ouvrir <Nom du Modèle> » MUST ouvrir le document complet, y compris les modifications de sections en cours, dans une vue éditable par les administrateurs pour les modèles éditables.

#### Scenario: Rubriques Markdown
- **WHEN** l’utilisateur ouvre `/templates/agents.md`, `/templates/coding_rules.md` ou `/templates/devops.md`
- **THEN** les titres et sous-titres génèrent les groupes d’onglets avec la même hiérarchie que les prompts
- **AND** le panneau commence par la ligne de titre Markdown source, suivie du texte propre à la section sélectionnée, à chaque profondeur

#### Scenario: Rubriques de gitignore
- **WHEN** l’utilisateur ouvre `/templates/.gitignore`
- **THEN** les titres des blocs de commentaires génèrent les onglets
- **AND** le panneau affiche le bloc de commentaires du titre source, suivi des motifs d’exclusion correspondants
- **AND** les onglets occupent plusieurs rangées si la largeur du panneau est insuffisante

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

### Requirement: Interface CAB adaptée aux écrans
L’interface CAB MUST adapter ses pages, sa navigation et ses fenêtres à la largeur disponible. La présentation existante en 3840 × 2160 MUST rester la référence sur grand écran. Les données, états et actions MUST rester accessibles.

#### Scenario: Grand écran de référence
- **WHEN** une page CAB est affichée en 3840 × 2160
- **THEN** elle conserve ses dispositions de référence et ses commandes.

#### Scenario: Détail d’un agent en 4K
- **WHEN** une page de détail d’agent est affichée en 3840 × 2160
- **THEN** ses blocs occupent toute la largeur disponible, avec au maximum quatre blocs de même largeur par ligne.

#### Scenario: Détail d’un agent en Full HD
- **WHEN** une page de détail d’agent est affichée avec une largeur disponible de 1920 pixels
- **THEN** quatre blocs restent sur la première ligne et la typographie varie progressivement avec la largeur jusqu’au référentiel 4K.

#### Scenario: Téléphone ou tablette
- **WHEN** la largeur disponible ne permet plus la présentation de référence
- **THEN** la navigation, les blocs et les fenêtres s’adaptent sans débordement horizontal de la page et les textes longs restent lisibles.

#### Scenario: Sessions sur écran contraint
- **WHEN** un tableau de sessions ou d’archives ne dispose pas de la largeur nécessaire
- **THEN** ses données et actions restent accessibles dans une présentation adaptée avec leurs libellés.

#### Scenario: Contenu et opérations préservés
- **WHEN** la présentation change selon la taille de l’écran
- **THEN** CAB conserve les mêmes données, les mises à jour en direct et les mêmes actions métier.

#### Scenario: Barres d’onglets sur plusieurs rangées
- **WHEN** les onglets d’un tableau, d’un lecteur ou d’une navigation dépassent la largeur disponible de leur panneau
- **THEN** les onglets passent à la ligne dans leur ordre initial, sur autant de rangées que nécessaire, sans défilement horizontal de la barre
- **AND** les onglets restent sélectionnables à la souris et au clavier, y compris sur les rangées suivantes
