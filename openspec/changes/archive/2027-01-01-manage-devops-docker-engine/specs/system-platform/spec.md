## ADDED Requirements

### Requirement: Observation du moteur Docker sur l’hôte CAB

CAB MUST présenter sur la page DevOps Docker un titre aligné sur DevOps Base de données et un bloc de style Projet, avec Éditer suivi de l’interrupteur 0/1.

#### Scenario: Inventaire complet ou partiel

- **WHEN** CAB observe les paquets installés et configurés sur l’hôte
- **THEN** CAB MUST afficher leurs versions et positionner l’interrupteur à 1 exactement lorsque containerd.io, docker-ce, docker-ce-cli, docker-buildx-plugin et docker-compose-plugin sont tous installés
- **AND** CAB MUST distinguer la version de Compose autonome et l’état du service Docker de la présence des paquets obligatoires.

#### Scenario: Inventaire indisponible

- **WHEN** CAB ne peut pas déterminer les paquets installés
- **THEN** CAB MUST afficher l’indisponibilité et suspendre les actions dépendant de cet état.

### Requirement: Opérations confirmées sur Docker et Compose

CAB MUST faire confirmer l’installation ou la désinstallation Docker dans un Overview et employer les moteurs APT et GitHub de CAB pour leurs opérations respectives.

#### Scenario: Installation du moteur

- **WHEN** un administrateur confirme l’installation Docker
- **THEN** CAB MUST activer la source APT Docker si nécessaire et installer les cinq paquets obligatoires
- **AND** CAB MUST installer Compose autonome via l’entrée GitHub docker/compose si demandé.

#### Scenario: Retrait du moteur

- **WHEN** un administrateur confirme le passage à 0
- **THEN** CAB MUST présenter les effets du plan APT et protéger les dépendances requises
- **AND** CAB MUST conserver Compose autonome, les données Docker, les comptes et les sources APT.

#### Scenario: Retrait de Compose autonome

- **WHEN** un administrateur confirme via Éditer le retrait de Compose autonome
- **THEN** CAB MUST employer le moteur GitHub pour retirer la copie gérée et préserver une copie tierce.

### Requirement: Intégration NVIDIA du moteur Docker

CAB MUST déterminer la présence des pilotes NVIDIA depuis les paquets hôte et afficher Drivers Nvidia avec Oui ou Non lors d’une observation fiable.

#### Scenario: Pilotes présents

- **WHEN** des paquets pilotes NVIDIA sont installés
- **THEN** CAB MUST ouvrir depuis Oui un Overview listant les versions des paquets APT associés
- **AND** CAB MUST installer la fiche APT nvidia-container-toolkit issue du catalogue lors d’une opération confirmée de provisionnement si le toolkit manque.

#### Scenario: Pilotes absents

- **WHEN** l’inventaire fiable ne contient aucun pilote NVIDIA
- **THEN** CAB MUST afficher Non et conserver le toolkit éventuellement présent.

### Requirement: Configuration idempotente du daemon Docker

CAB MUST fusionner les réglages gérés avec le contenu existant de daemon.json puis valider le candidat avant toute écriture atomique.

#### Scenario: Installation neuve

- **WHEN** aucune configuration Docker n’existe
- **THEN** CAB MUST initialiser syslog avec le tag docker-{{.Name}} et le mode non-blocking, et laisser Docker appliquer sa liste par défaut pour les registres non sécurisés
- **AND** CAB MUST configurer le runtime NVIDIA si le pilote est présent et le runtime disponible.

#### Scenario: Reprise et réapplication

- **WHEN** une configuration existe déjà
- **THEN** CAB MUST reprendre sa liste de registres non sécurisés et préserver les autres réglages hors périmètre
- **AND** CAB MUST éviter une réécriture et un redémarrage si la configuration résultante est identique.

#### Scenario: Ajustement à la liste observée

- **WHEN** la liste des registres non sécurisés évolue hors de CAB
- **THEN** l’éditeur MUST reprendre la liste lue dans le fichier de l’hôte
- **AND** CAB MUST relire la liste après un retrait confirmé d’une entrée existante.

#### Scenario: Activation en échec

- **WHEN** la validation ou l’activation de la configuration échoue
- **THEN** CAB MUST préserver ou restaurer la configuration précédente, selon l’étape atteinte, et rendre l’échec visible.
