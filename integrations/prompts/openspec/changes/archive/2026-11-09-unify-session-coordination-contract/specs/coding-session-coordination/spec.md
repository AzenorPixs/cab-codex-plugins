## ADDED Requirements

### Requirement: Contrat de coordination commun aux sept prompts
SCM, SCMP, CISM, CISMP, ISM, ISMP et ACSP SHALL référencer `SESSION_COORDINATION.md` depuis le référentiel résolu par DEVOPS.md. Cette référence SHALL être non exécutable et SHALL définir les responsabilités et frontières métier sans copier les commandes du transport ni étendre les autorisations du mandat.

#### Scenario: Chargement du contrat commun
- **WHEN** l'un des sept prompts est exécuté
- **THEN** son agent charge la référence commune et applique les seules obligations compatibles avec son rôle et son mandat

### Requirement: Responsabilité et boucle de coordination
L'agent direct ou l'orchestrateur piloté SHALL déclarer les dépendances, publier les preuves validées, consulter et acquitter les avis. ACSP SHALL relayer au parent. Les consultations SHALL intervenir à l'entrée, à la reprise, avant sélection ou unité dépendante, après validation utile et avant pause ou clôture. Un avis SHALL NOT satisfaire seul un critère ni réveiller une pause.

#### Scenario: Réception puis revalidation
- **WHEN** un avis est consulté à une frontière active
- **THEN** le propriétaire vérifie les sources et ses critères avant d'acquitter son traitement

#### Scenario: Capacité indisponible
- **WHEN** le protocole ne fournit pas une coordination compatible
- **THEN** la session signale la limite et continue les travaux indépendants autorisés sans démarrer une infrastructure implicitement

#### Scenario: Politique du parent
- **WHEN** ACSP rapporte une dépendance à SCMP ou CISMP ou ISMP
- **THEN** le parent applique respectivement la poursuite SCM ou les conditions explicites de pause ou arrêt de son propre mandat
