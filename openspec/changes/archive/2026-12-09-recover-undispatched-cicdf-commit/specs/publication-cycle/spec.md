## MODIFIED Requirements

### Requirement: Versionnage CICDF à partir des sources qualifiées

Une livraison CICDF du cycle Publication MUST prendre sa version depuis les sources préparées et leurs reçus. Les opérations du RUN MUST conserver les octets du project.env principal.

#### Scenario: Construction avec la version attestée
- **WHEN** la version d’une publication CICDF est préparée et qualifiée
- **THEN** CAB vérifie le reçu de préparation et le digest de la configuration principale
- **AND** CAB transmet la version attestée au build du commit gelé et à la publication sans modifier project.env.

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
