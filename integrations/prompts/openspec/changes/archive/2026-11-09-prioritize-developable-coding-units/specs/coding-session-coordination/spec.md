## ADDED Requirements

### Requirement: Sélection d’une unité réellement développable

CISM et CISMP MUST identifier avant sélection une unité avec tâches, livrable, fichiers, critères, contrôles exécutables et prérequis vérifiés. Pour un mandat de développement, ils MUST privilégier une unité de réalisation utile et validable et les prérequis débloquants réalisables, avant un audit isolé. Ils MUST distinguer développement réalisable, conception à proposer, décision développeur et intégration indisponible.

#### Scenario: Audit disponible et code réalisable ailleurs

- **WHEN** un candidat ne permet qu’un audit et un autre offre une unité de code réalisable compatible avec le mandat
- **THEN** la sélection privilégie l’unité de code et explique son périmètre et ses contrôles.

#### Scenario: Aucun développement établi

- **WHEN** seul un travail préparatoire est établi après examen ciblé des candidats pertinents
- **THEN** la session l’annonce explicitement et identifie les décisions ou prérequis empêchant le développement sans présenter l’audit comme une réalisation.

### Requirement: Autonomie technique dans le change validé

Dans le périmètre validé, l’agent direct ou l’orchestrateur en pilotage MUST décider des détails techniques internes compatibles avec les contrats adoptés et réaliser les dépendances internes autorisées. Il MUST proposer une solution concrète aux décisions réservées au développeur. Il MUST NOT adopter une exigence nouvelle, étendre le périmètre, allouer des ressources supplémentaires ou contourner une permission sous cette autonomie.

#### Scenario: Choix interne

- **WHEN** plusieurs structures internes conformes satisfont les mêmes critères sans changer de contrat public
- **THEN** l’agent compétent choisit, justifie et teste sans nouvelle validation métier ; les validations de mandats pilotés restent requises.

#### Scenario: Arbitrage métier nécessaire

- **WHEN** un choix change le comportement métier ou une exigence validée
- **THEN** la session présente les options et une recommandation puis attend la validation applicable pour cette seule opération.

### Requirement: Coordination fondée sur la réservation effective

Les sessions MUST vérifier propriétaire, projet, unité, fichiers, ressources et portée actuelle des réservations avant de conclure à un conflit. Un chat ouvert, un titre, un état SGS ou une pause MUST NOT constituer à lui seul une réservation de tout un change. Une réservation exclusive existante MUST rester protégée jusqu’à libération ou accord autorisé.

#### Scenario: Chat ouvert sans réservation établie

- **WHEN** un autre chat porte le code du change sans réservation vérifiable
- **THEN** la session vérifie le travail effectif et organise l’exclusivité d’écriture sans exclure automatiquement le change ni présumer sa disponibilité.

#### Scenario: Réservation exclusive

- **WHEN** CAB réserve le change entier à un autre RUN
- **THEN** la session coordonne avec son propriétaire ou choisit une autre unité admissible sans contourner la réservation.

### Requirement: Avis de dépendance et capacités disponibles

CISM et CISMP MUST utiliser seulement les interfaces de coordination disponibles et autorisées du contrat installé, sans bloquer le travail indépendant en cas d’indisponibilité. Les déclarations MUST identifier projet, session, RUN, change, tâche ou capacité et critère ; les avis MUST référencer une preuve datée et sa portée. Le destinataire MUST revalider ses critères, distinguer livraison et traitement, et préserver une pause explicite.

#### Scenario: Avis reçu

- **WHEN** un avis annonce une tâche ou capacité validée
- **THEN** la session active réévalue ses propres critères aux frontières de travail et ne déduit ni permission ni reprise d’une pause.

#### Scenario: Brique non activée

- **WHEN** la boîte de coordination n’est pas disponible ou qualifiée sur le runtime installé
- **THEN** la session signale la limite, conserve les références utiles dans le suivi autorisé et poursuit les unités indépendantes sans installation implicite.

#### Scenario: Prérequis dans un autre change

- **WHEN** un prérequis est réalisable dans un change distinct
- **THEN** avant sélection il est examiné comme candidat débloquant ; après sélection la session coordonne ou soumet une extension sans abandonner silencieusement la cible unique.
