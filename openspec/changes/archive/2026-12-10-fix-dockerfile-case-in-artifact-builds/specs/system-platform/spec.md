## ADDED Requirements

### Requirement: Sélection du Dockerfile dans les livraisons CI/CD

CAB MUST appliquer la même sélection et les mêmes contrôles de fichier en CI/CD et dans la Fabrique.

#### Scenario: Dockerfile dans un instantané Git

- **WHEN** CAB construit une image depuis un instantané Git
- **THEN** CAB sélectionne et contrôle le fichier dans la racine de l'instantané, avec priorité à `dockerfile` sur `Dockerfile`
- **AND THEN** Docker reçoit pour `--file` le chemin contrôlé dans cet instantané
