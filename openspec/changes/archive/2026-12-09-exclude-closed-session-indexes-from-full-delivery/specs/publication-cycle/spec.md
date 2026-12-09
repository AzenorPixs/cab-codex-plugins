## MODIFIED Requirements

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

#### Scenario: Index encore ouvert d’un RUN clôturé

- **WHEN** la capture intégrale rencontre l’index isolé encore ouvert d’un RUN clôturé
- **THEN** CAB MUST exclure ses entrées propres de la capture et conserver l’index et ses preuves.
- **AND** CAB MUST continuer à examiner les sources de la copie de travail, l’index commun et les autres index admissibles.
