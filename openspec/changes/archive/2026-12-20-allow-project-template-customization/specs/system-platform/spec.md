## MODIFIED Requirements

### Requirement: Provisionnement et synchronisation des documents d’un projet

CAB MUST créer BUILD.md, PROJECT.md, TECHNICAL.md, README.md et DEVELOPMENT_MAP.md depuis les squelettes génériques lorsqu’ils manquent. CAB MUST dériver CODING_RULES.md à partir du modèle effectif. CAB MUST gérer séparément la synchronisation d’AGENTS.md et de .gitignore pour chaque projet. La position 1 s’applique en l’absence de préférence enregistrée.

#### Scenario: Créer ou réconcilier un projet

- **WHEN** CAB crée ou réconcilie un projet admissible
- **THEN** CAB crée de façon exclusive les seuls squelettes manquants
- **AND** CAB compare AGENTS.md au modèle rendu avec l’identité du projet et le réactualise en cas de divergence si sa synchronisation est à 1
- **AND** CAB compare et synchronise .gitignore avec les octets du modèle générique si sa synchronisation est à 1
- **AND** CAB exclut les fichiers dont la synchronisation est à 0 du provisionnement et de la réconciliation automatique
- **AND** une cartographie DEVELOPMENT_MAP.md existante reste la source de vérité
- **AND** CAB conserve les sections de CODING_RULES.md dont les variables de publication correspondent à PROJECT_LANGUAGES
- **AND** CAB conserve uniquement le socle introductif de CODING_RULES.md en l’absence de correspondance

#### Scenario: Modifier la source administrative

- **WHEN** AGENTS.md, .gitignore, CODING_RULES.md ou ses variables de publication changent dans le catalogue générique
- **THEN** CAB recalcule les documents dérivés des projets concernés, en excluant les fichiers dont la synchronisation est à 0
- **AND** la réconciliation automatique préserve une révision locale divergente avant remplacement

#### Scenario: Personnaliser un modèle depuis un projet

- **WHEN** un administrateur ouvre la fiche AGENTS.md ou .gitignore d’un projet
- **THEN** CAB affiche l’interrupteur « Synchronisation avec le Modèle générales » à droite de la ligne du bouton d’ouverture
- **AND** en position 1, « Enregistrer le Modèle » est visible et désactivé
- **AND** en position 0, l’administrateur peut modifier et enregistrer les sections ou le document intégral
- **AND** CAB refuse toute écriture avec une empreinte locale périmée ou sur un chemin réservé par Git
- **AND** CAB conserve le choix en PostgreSQL et diffuse son changement via le catalogue Electric filtré par projet

#### Scenario: Réactiver la synchronisation

- **WHEN** un administrateur passe de 0 à 1
- **THEN** CAB compare le SHA-256 du fichier au SHA-256 du modèle général effectif, rendu pour AGENTS.md et brut pour .gitignore
- **AND** si les empreintes divergent, CAB demande confirmation dans un overview indiquant la perte définitive des modifications propres au projet
- **AND** une annulation conserve le fichier et la position 0
- **AND** CAB refuse une confirmation dès que le fichier ou le modèle a changé
- **AND** après confirmation valide, CAB remplace le fichier sans créer de sauvegarde de la personnalisation et enregistre la position 1
- **AND** si les empreintes concordent, CAB enregistre la position 1 sans remplacement ni confirmation
