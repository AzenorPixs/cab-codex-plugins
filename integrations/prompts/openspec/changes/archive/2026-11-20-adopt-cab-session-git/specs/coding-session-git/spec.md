## ADDED Requirements

### Requirement: Opérations Git de session confiées à CAB
CAB MUST enregistrer l’état Git initial et réserver les chemins avant écriture. CAB MUST indexer uniquement les fichiers de la session après validation dans son index isolé. Les travaux étrangers MUST être préservés.

#### Scenario: Une étape est vérifiée
- **WHEN** l’agent a modifié des chemins réservés et l’étape est contrôlée
- **THEN** CAB indexe ces seuls chemins dans l’index de la session

### Requirement: Livraison autorisée par CAB
Une livraison autorisée MUST être demandée à CAB avec une nouvelle version choisie par l’agent direct ou l’orchestrateur piloté. CAB MUST gérer le commit, le tag de version sans v, PROJECT_VERSION, les envois et les builds et releases DIU applicables. L’agent MUST suivre le même reçu sans rejouer un effet incertain.

#### Scenario: Livraison explicitement exclue
- **WHEN** le développeur exige une clôture sans livraison
- **THEN** le change est contrôlé et archivé et CAB libère les réservations sans commit, tag ni envoi

#### Scenario: Périmètre concurrent
- **WHEN** d’autres fichiers existent hors du mandat ou sont réservés par une autre session
- **THEN** CAB conserve ces fichiers et ne les inclut pas implicitement dans la livraison

## REMOVED Requirements

### Requirement: Livraison SCM et SCMP par DIU en root

**Reason**: Remplacée par le parcours CAB et l’index isolé de la session.

### Requirement: Intégralité inconditionnelle des fichiers versionnés

**Reason**: Remplacée par le parcours CAB et l’index isolé de la session.

### Requirement: Résultats et reprise vérifiables

**Reason**: Remplacée par le parcours CAB et l’index isolé de la session.

### Requirement: Inventaire et validation avant livraison SCM

**Reason**: Remplacée par le parcours CAB et l’index isolé de la session.

### Requirement: Réconciliation avant livraison SCM

**Reason**: Remplacée par le parcours CAB et l’index isolé de la session.

### Requirement: Mise à jour CI/CD de project.env

**Reason**: Remplacée par le parcours CAB et l’index isolé de la session.

### Requirement: Inclusion des nouveaux fichiers non ignorés

**Reason**: Remplacée par le parcours CAB et l’index isolé de la session.

### Requirement: Absence d’exclusion supplémentaire lors de la CI/CD

**Reason**: Remplacée par le parcours CAB et l’index isolé de la session.

