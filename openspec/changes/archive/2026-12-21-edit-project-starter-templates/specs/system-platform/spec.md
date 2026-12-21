## ADDED Requirements

### Requirement: Édition des squelettes locaux depuis le catalogue du projet

Les administrateurs MUST pouvoir éditer BUILD.md, PROJECT.md, TECHNICAL.md et README.md depuis les fiches de Modèles du projet avec l’éditeur du catalogue général. L’édition MUST rester locale au projet.

#### Scenario: Modifier un document local

- **WHEN** un administrateur ouvre une des quatre fiches existantes dans un projet autorisé
- **THEN** l’éditeur permet de modifier les sections et le document complet, et d’enregistrer le modèle
- **AND** CAB inscrit PROJECT_VERSION lorsqu’il est disponible et actualise l’empreinte et les compteurs dans le catalogue et sa projection Electric
- **AND** le modèle général et les fichiers des autres projets restent inchangés

#### Scenario: Protéger la révision et les droits

- **WHEN** une écriture est demandée avec une empreinte périmée, sur un chemin réservé par Git, ou par un compte sans droits d’administration
- **THEN** CAB refuse l’écriture et conserve le fichier courant
- **AND** un conflit de révision conserve le brouillon dans l’éditeur

#### Scenario: Enregistrer une fiche technique volumineuse

- **WHEN** la fiche TECHNICAL.md est enregistrée avec une révision courante et un contenu UTF-8 d’au plus 2 Mio après inscription de la version
- **THEN** CAB applique la même limite lors de l’enregistrement, de la consultation et de l’actualisation du catalogue
