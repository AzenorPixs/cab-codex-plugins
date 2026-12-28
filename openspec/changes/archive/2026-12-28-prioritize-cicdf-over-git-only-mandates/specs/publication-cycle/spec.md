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

#### Scenario: Interruption après préparation de la version et avant le commit

- **WHEN** la préparation et la projection de la version sont attestées, le commit est en attente ou marqué en cours sans effet Git et toutes les étapes aval restent vierges
- **THEN** CAB MUST accepter comme preuve d’arrêt du worker le reçu d’interruption corrélé à la livraison, au plan et à l’exécuteur, ou la disparition vérifiée de cet exécuteur
- **AND** CAB MUST revérifier sous verrou les preuves de version, d’index, de révision et de références avant de reprendre le commit de la même livraison sous autorité administrative
- **AND** CAB MUST conserver le reçu UNKNOWN d’origine et les preuves de préparation et de projection, et refuser le dispatch si un effet ou une divergence est observé.

#### Scenario: Livraison complète avec GIT ou GITF

- **WHEN** un RUN porte CICDF et aussi GIT ou GITF
- **THEN** CAB MUST préparer la version publique et proposer le périmètre projet avec les artefacts configurés
- **AND** CAB MUST refuser le périmètre change et conserver tous les mandats enregistrés
- **AND** les règles de capture, de protection et d’attestation CICDF MUST s’appliquer.
