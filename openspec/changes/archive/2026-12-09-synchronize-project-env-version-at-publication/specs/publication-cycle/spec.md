## MODIFIED Requirements

### Requirement: Versionnage CICD isolé dans le worktree
CAB MUST qualifier la version d’une livraison CICD isolée dans son worktree et transmettre la version attestée aux opérations de construction et de publication du paquet. CAB MUST réserver le project.env de la copie principale à Publication, n’aligner que PROJECT_VERSION après le commit local et refuser une divergence de configuration.

#### Scenario: Livraison depuis un worktree
- **WHEN** une livraison CICD a préparé ses versions publiques dans un worktree et utilise un commit gelé pour construire ses artefacts
- **THEN** CAB vérifie le reçu de préparation et utilise cette version pour construire et publier
- **AND** CAB aligne uniquement PROJECT_VERSION après le commit local et ne projette pas l’arbre publié dans la copie principale.

#### Scenario: Contrôle du Changelog isolé
- **WHEN** le Changelog est réservé et indexé pour l’Action de Publication d’un RUN isolé
- **THEN** CAB rapproche le Changelog de l’index du RUN dans son worktree.

#### Scenario: Reprise de la sélection de version
- **WHEN** la prochaine livraison CICD isolée sélectionne une version
- **THEN** CAB tient compte des versions déjà livrées par ce parcours.

#### Scenario: Interruption du contrôle de projection avant commit
- **WHEN** la version isolée est attestée et que CAB a prouvé l’absence de commit, de tag et d’effet de livraison en aval
- **THEN** CAB conserve le reçu initial et permet une reprise administrative autorisée après requalification du même RUN
- **AND** CAB reprend uniquement les étapes qui n’ont pas été lancées et protège la copie principale.

### Requirement: Versionnage CICDF à partir des sources qualifiées

Une livraison CICDF du cycle Publication MUST prendre sa version depuis les sources préparées et leurs reçus. CAB MUST réserver la configuration principale à Publication, préserver ses autres octets et aligner uniquement PROJECT_VERSION après le commit local.

#### Scenario: Construction avec la version attestée
- **WHEN** la version d’une publication CICDF est préparée et qualifiée
- **THEN** CAB vérifie le reçu de préparation et le digest de la configuration principale
- **AND** CAB transmet la version attestée au build du commit gelé et à la publication après alignement de la version déclarée.

#### Scenario: Ancienne copie locale d’une livraison sans projection
- **WHEN** une modification admissible figure dans le dossier de travail, l’index commun ou un index de session couvert par CICDF ou GITF
- **THEN** CAB MUST l’inclure dans la capture, quelles que soient son origine, sa date et sa ressemblance avec un état historique
- **AND** les protections des fichiers, des index concurrents et des effets incertains MUST continuer à s’appliquer.

#### Scenario: Livraison complète Git seule
- **WHEN** la capture intégrale est demandée sous GITF
- **THEN** CAB MUST appliquer les mêmes règles d’admissibilité qu’avec CICDF
- **AND** CAB ne génère ni ne publie d’artefact.

#### Scenario: Fichier de test suivi dans une livraison complète
- **WHEN** une modification ou une suppression admissible concerne une source de test suivie par Git
- **THEN** la capture et le commit complets CICDF et GITF MUST l’inclure, y compris lorsqu’elle figure dans l’index commun
- **AND** les artefacts temporaires de test restent exclus.
