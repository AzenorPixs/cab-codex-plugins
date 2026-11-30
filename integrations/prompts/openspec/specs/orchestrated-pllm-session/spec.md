# orchestrated-pllm-session Specification

## Purpose

Définir l'indépendance des prompts pilotés vis-à-vis des solutions techniques
et l'autorité du protocole résolu via AGENTS.md du projet cible. Les contrats
techniques appartiennent au référentiel désigné par cette résolution ; les
prompts définissent les contrats métier, sans nom de fichier local imposé.

## Requirements

### Requirement: Prompts indépendants des solutions techniques
Les onze prompts pilotés MUST conserver leur contrat métier. ACSP, CISMP, ISMP
et SCMP MUST utiliser CAB ; les sept autres MUST conserver la résolution du
protocole du projet. Tous MUST rester indépendants des fournisseurs et modèles
et référencer le contrat technique distribué sans recopier ses transports,
commandes, routes ou procédures de maintenance dans les prompts.

#### Scenario: Consultation d'un prompt piloté
- **WHEN** un agent prépare une session pilotée
- **THEN** le prompt définit le travail métier et renvoie au protocole applicable, CAB obligatoire pour les quatre prompts de codage

### Requirement: Autorité du protocole et lecture préalable
Les agents de SCMP/CISMP/ISMP/ACSP MUST charger CAB distribué avant leur mandat.
Pour les autres prompts pilotés, les agents MUST résoudre le protocole via
AGENTS. Les références nécessaires MUST être connues sans fichier local imposé.
Une capacité essentielle absente MUST suspendre les opérations qui la requièrent
sans autorisation inventée ; toute propagation MUST être explicitement autorisée.

#### Scenario: Copie consommatrice à mettre à jour
- **WHEN** une copie consommatrice reste ancienne
- **THEN** la session conserve les sources désignées et ne réalise ni n’annonce une propagation sans mandat distinct

#### Scenario: Profil indisponible
- **WHEN** le profil CAB d’un des quatre prompts de codage est absent ou incompatible
- **THEN** la session signale l’exception et ne choisit pas de protocole alternatif pour commencer le codage

### Requirement: Centralisation et conservation des politiques techniques

Le protocole MUST centraliser le profil technique, la sélection et la
continuité des modèles, leurs prévols et replis, les accords de transmission,
les mécanismes sécurisés de secrets, la maintenance, les permissions,
la coordination, la récupération et la clôture. La centralisation MUST
préserver les politiques et autorisations déjà validées, leurs preuves et
les décisions réservées au développeur. Les prompts MUST NOT les redéfinir.

#### Scenario: Reprise d'une session

- **WHEN** une session reprend ou passe à un autre sous-job
- **THEN** les agents appliquent la continuité et les accords du protocole, réconcilient les effets et ne rejouent aucune permission consommée.

#### Scenario: Maintenance du profil

- **WHEN** une maintenance technique est nécessaire
- **THEN** son périmètre, ses permissions, sa coordination et ses contrôles de reprise sont vérifiés dans le seul protocole, sans extension du travail métier.

### Requirement: Clôture conforme à la finalité métier

Le contrat technique MUST distinguer diagnostic, préparation, implémentation
et revalidation d'archive. Il MUST NOT imposer une écriture métier, une
implémentation, une création de change, un archivage ou une livraison
fonctionnelle absents de la finalité autorisée. Une clôture MUST conserver
les preuves métier et techniques applicables ; une incompatibilité MUST
être rapportée sans fabriquer un résultat.

#### Scenario: Préparation sans manque de couverture

- **WHEN** GSCMP démontre une couverture complète sans écriture nécessaire
- **THEN** il peut conclure avec zéro change créé, les seuls rapports et état autorisés, et les contrôles techniques applicables à cette finalité.

#### Scenario: Audit avec constats non corrigés

- **WHEN** un audit a terminé l'analyse et la restitution requises
- **THEN** sa clôture n'exige aucune correction, coche historique, implémentation ou nouvel archivage non autorisé.

### Requirement: Contrat métier commun des couples direct et piloté

Les couples ACSM/ACSMP, CISM/CISMP, DOP/DOPP, GSCM/GSCMP, ISM/ISMP,
PPSC/PPSCP, RCAM/RCAMP, SPCM/SPCMP, RSM/RSMP et SCM/SCMP MUST partager
un contrat métier porté par le prompt direct. La variante MUST le lire
intégralement et MUST NOT en modifier les conditions, autorisations, paramètres
métier, livrables, validations ou critères de réussite.

#### Scenario: Rappel métier dans une variante

- **WHEN** une variante pilotée reformule une règle du prompt direct
- **THEN** ce rappel MUST NOT créer de dérogation ; toute divergence MUST être signalée avant l’action concernée.

### Requirement: Adaptation du seul pilotage

La variante pilotée MAY adapter acteurs, mandats, réservations, preuves
techniques, état de reprise et clôture technique selon le protocole. Elle
MUST NOT étendre les objectifs ou le périmètre métier. Les décisions réservées
au développeur MUST rester identiques.

#### Scenario: Adaptation des acteurs

- **WHEN** un travail autorisé passe du mode direct au mode piloté
- **THEN** l’orchestrateur et l’agent de codage MUST respecter les mêmes limites métier avec les seuls mandats et contrôles techniques supplémentaires du protocole.

### Requirement: Admissibilité et approbation communes

ISM/ISMP, SPCM/SPCMP et CISM/CISMP MUST appliquer la même admissibilité,
avec réemploi prioritaire et création limitée à un besoin résiduel indépendant
démontré. Une réservation MUST NOT créer d’autorisation métier ni permettre
un doublon ou le contournement d’une validation.

#### Scenario: Réservation d’un candidat parmi plusieurs

- **WHEN** plusieurs changes sont admissibles selon ISM avant la réservation
- **THEN** réserver un seul candidat MUST NOT déclencher la validation automatique réservée au cas d’un unique change admissible ; la validation métier requise MUST être conservée.

#### Scenario: Changes actifs indisponibles et besoin indépendant

- **WHEN** aucun change actif n’est admissible pour la phase demandée et qu’un besoin résiduel indépendant est démontré dans les spécifications validées
- **THEN** SPCM/SPCMP et CISM/CISMP MUST appliquer les mêmes conditions métier de préparation, préserver la couverture des changes bloqués ou réservés et MUST NOT créer de doublon pour contourner leur indisponibilité.

### Requirement: Exécution sans limite temporelle dans les prompts

Tous les prompts du catalogue, en direct comme en pilotage, MUST NOT fixer
une durée maximale d’exécution, une échéance d’arrêt ou un délai de progression
déclenchant un gel ou une clôture. Les conditions de terminaison métier,
les blocages prouvés, les limites techniques imposées par l’environnement
et les instructions explicites du développeur MUST rester applicables.

#### Scenario: Travail autorisé encore réalisable

- **WHEN** du travail autorisé reste réalisable et qu’aucune condition de terminaison ni interruption légitime n’est établie
- **THEN** l’agent MUST poursuivre selon le contrat du prompt, sans arrêter ni clore l’invocation au seul motif du temps écoulé.

#### Scenario: Progression d’un mandat contrôlée

- **WHEN** l’orchestrateur contrôle la progression d’un mandat
- **THEN** il MUST utiliser l’état observé et les preuves ; un délai écoulé ou une absence de sortie seuls MUST NOT déclencher le gel du mandat.

#### Scenario: Mesures et suivi de la session

- **WHEN** l’agent relève des durées ou applique une cadence de suivi
- **THEN** ces mesures ou cadences MUST NOT être interprétées comme des limites d’exécution.

#### Scenario: Rappel du compactage dans un prompt de session pilotée

- **WHEN** un prompt de session pilotée rappelle la cadence de compactage
- **THEN** il MUST renvoyer aux modalités du protocole résolu via AGENTS.md, sans dupliquer une cadence fixe ; le temps écoulé seul MUST NOT imposer un arrêt ou un gel de session.

### Requirement: Lecture seule préservée dans les analyses

ACSMP et DOPP MUST préserver les interdictions métier de tests, constructions
et corrections de leurs contrats directs. Les seuls prévols techniques et le
checkpoint déjà autorisés MUST conserver leur périmètre distinct.

#### Scenario: Analyse pilotée en lecture seule

- **WHEN** ACSMP ou DOPP applique le contrat d’analyse de sa variante directe
- **THEN** le pilotage MUST NOT autoriser de test applicatif, PostgreSQL ou navigateur, de construction ou de correction ; les seuls prévols techniques et l’état de reprise déjà autorisés MUST conserver leur périmètre distinct.

### Requirement: Clôture du seul RUN

L’existence d’un autre RUN MUST NOT constituer à elle seule un échec métier.
Ses réservations et effets pertinents MUST être réconciliés ; les contrôles
de clôture du seul RUN et les ressources partagées MUST rester protégés.

#### Scenario: Clôture du RUN et ressources partagées

- **WHEN** les critères métier du cycle et les contrôles de clôture du seul RUN sont prouvés
- **THEN** l’existence d’un autre RUN MUST NOT constituer à elle seule un échec métier ; ses réservations et effets pertinents MUST être réconciliés et les ressources partagées MUST être préservées.
