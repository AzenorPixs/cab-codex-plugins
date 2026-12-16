# corrective-incident-queue Specification

## Purpose
Déclarer, réserver, coordonner et résoudre durablement les incidents CAB depuis
les sessions directes ou pilotées, par FIFO ou lots de causes communes justifiés.

## Requirements

### Requirement: CCAB coordonné et persistant
CCAB SHALL fournir service, plugin, skill et commande aux sessions directes/pilotées. Un orchestrateur désigné SHALL connaître le contrat et prendre la plus ancienne entrée par défaut. Il MAY regrouper des entrées communes en lot justifié avec résolution individuelle. Une réservation SHALL éviter le traitement concurrent.

#### Scenario: Lot commun
- **WHEN** le correcteur identifie plusieurs entrées de même cause
- **THEN** il traite un lot tracé et vérifie séparément la résolution auprès de chaque déclarant

#### Scenario: Interruption du correcteur
- **WHEN** une prise est interrompue
- **THEN** son reçu persistant permet reprise contrôlée sans double traitement

### Requirement: Qualification et livraison des incidents
Le correcteur SHALL coordonner les déclarants et qualifier défaut code/documentation ou faux positif sur preuves. Toute modification SHALL suivre SCM, version, CI/CD et CABU approprié ; un faux positif SHALL fournir une méthode de reprise vérifiée.

#### Scenario: Correction documentaire
- **WHEN** la documentation suffit à résoudre l’incident
- **THEN** le correcteur peut la livrer sous version avec retour aux déclarants

### Requirement: Nettoyage après réponse et clôture
CCAB SHALL permettre le nettoyage ciblé d'une entrée après résolution et réponse vérifiée au déclarant. Une entrée non résolue SHALL NOT être supprimée. Les reçus nécessaires aux autres entrées SHALL être conservés. Le nettoyage SHALL NOT modifier les RUN, permissions ou accès. La file SHALL NOT servir d'archive.

#### Scenario: Entrée traitée avec une autre encore ouverte
- **WHEN** une entrée est résolue après réponse au déclarant alors qu'une autre reste ouverte
- **THEN** le nettoyage de l'entrée résolue est permis et l'entrée ouverte reste intacte

#### Scenario: Entrée non résolue
- **WHEN** un nettoyage individuel cible une entrée non résolue
- **THEN** il est refusé sans suppression

#### Scenario: Claim expiré d'une entrée résolue
- **WHEN** le responsable renouvelle une réservation expirée avant la purge
- **THEN** l'état RESOLVED, la résolution et les preuves sont conservés ; aucun autre claim actif ne peut être dérobé

### Requirement: Traitement et nettoyage par lot
Le correcteur MAY traiter ensemble des entrées dont les causes ou dépendances le justifient, puis les nettoyer séparément ou ensemble. Un lot de nettoyage SHALL être atomique et refuser toute suppression si une entrée ciblée n'est pas résolue.

#### Scenario: Nettoyage par lot
- **WHEN** plusieurs entrées traitées ensemble sont résolues et leurs réponses vérifiées
- **THEN** elles peuvent être nettoyées ensemble sans attendre les entrées extérieures au lot

### Requirement: Clôture après traitement sans correctif
CCAB SHALL permettre de solder une entrée examinée sans correctif au moyen de la classification `no-fix`, distincte de `false-positive`. La résolution SHALL expliquer la méthode, les raisons de l'absence de correctif et les limites résiduelles ; le déclarant SHALL être identifié dans les retours vérifiés. La publication SHALL être absente pour cette classification. Cette clôture SHALL NOT prouver la réparation des données, autoriser un effet ni lever une protection.

#### Scenario: Traitement sans correctif
- **WHEN** une entrée a été examinée et ne conduit pas à un correctif
- **THEN** le correcteur peut la solder avec `no-fix`, sa justification et ses limites, sans renseignement de livraison fictif

#### Scenario: Preuve de livraison fictive
- **WHEN** une résolution `no-fix` inclut une livraison
- **THEN** CCAB refuse la résolution

### Requirement: Purge globale conditionnelle des entrées traitées
Sur demande explicite du développeur, CCAB SHALL vérifier et purger atomiquement l'ensemble des entrées et reçus de file uniquement lorsque toutes les entrées sont `RESOLVED`. Une entrée non traitée SHALL empêcher toute suppression. Cette opération SHALL NOT modifier les RUN, leurs accès, permissions ou autres données CAB.

#### Scenario: Une entrée non traitée
- **WHEN** la purge est demandée alors qu'une entrée est ouverte ou réservée
- **THEN** aucune entrée ni aucun reçu de file n'est supprimé

#### Scenario: Toutes les entrées traitées
- **WHEN** la purge est demandée et toutes les entrées sont résolues
- **THEN** les entrées et reçus CCAB sont supprimés dans la même transaction sans modifier les RUN

### Requirement: Coordination CCAB entre projets
Le déclarant et le correcteur CCAB désigné par le développeur MAY échanger les seules identités et preuves nécessaires au traitement d'un incident déclaré, même lorsque leurs chats sont rattachés à des projets différents. Le développeur a explicitement autorisé cette coordination. Les participants SHALL vérifier l'identité et le rôle du destinataire et les permissions techniques applicables ; ils SHALL NOT transmettre de secret ni étendre un mandat métier par ce seul échange.

#### Scenario: Correcteur CAB et déclarant d'un autre projet
- **WHEN** une session a déclaré un incident CCAB et que le correcteur désigné demande les preuves nécessaires
- **THEN** elle peut communiquer ces preuves sans redemander au développeur une approbation pour chaque échange
- **AND** les permissions de la plateforme et les frontières du change restent applicables

### Requirement: Validation et réparation ciblée de l’outbox

Le broker MUST valider le schéma des preuves CCAB avant toute nouvelle mise en file. Il MAY remplacer uniquement les preuves invalides d’une entrée historique par des preuves valides lors d’une soumission de même identité et de mêmes autres champs. Il MUST conserver sa date et les autres entrées, et MUST acquitter uniquement après succès du relais.

#### Scenario: Nouvelle empreinte mal formée
- **WHEN** une preuve ne contient pas un SHA-256 hexadécimal complet
- **THEN** la déclaration est refusée avant création de l’entrée locale

#### Scenario: Correction ciblée d’une ancienne preuve invalide
- **WHEN** le déclarant reprend la même identité et les mêmes champs avec des preuves valides
- **THEN** seules les preuves sont actualisées et la même entrée est relayée puis acquittée sur succès

#### Scenario: Modification étrangère ou preuve déjà valide
- **WHEN** un autre champ diffère ou qu’une preuve valide est remplacée
- **THEN** la correction est refusée et l’entrée existante reste intacte

### Requirement: File locale compatible avec le groupe

Le reporting du broker MUST accepter les répertoires 0770 et 2770 détenus par
son utilisateur ainsi que les anciens modes privés compatibles. Les fichiers
nouvellement créés MUST être en 0770. Les liens et accès aux autres comptes
incompatibles avec la confidentialité MUST être refusés.

#### Scenario: Répertoire local normalisé
- **WHEN** la file locale est détenue par le broker et en 2770
- **THEN** le broker peut enregistrer, relayer et relire les déclarations

### Requirement: Mandat correctif porté par l'invocation CCAB
L'invocation explicite du plugin, du skill ou de la commande CCAB SHALL constituer le mandat développeur des correctifs CAB nécessaires au traitement des incidents sous SCM avec CICD. Ce mandat SHALL couvrir OpenSpec, réalisation, tests, documentation, distribution, livraison et activation nécessaires sans nouvelle confirmation générique pour chaque correctif, fichier ou étape. Les permissions techniques, restrictions explicites et mandats des projets consommateurs SHALL rester applicables.

#### Scenario: Nouveau correctif CAB nécessaire pendant le traitement
- **WHEN** CCAB identifie une correction CAB nécessaire à un incident pris en charge
- **THEN** il peut spécifier, réaliser, qualifier et livrer cette correction par SCM/CICD dans le mandat de l'invocation, sans redemander ce mandat au développeur

#### Scenario: Fichier du projet déclarant
- **WHEN** la réparation exige de prendre en charge un fichier préexistant du projet déclarant
- **THEN** CCAB conserve l'autorisation applicable à ce fichier et le mandat de ce projet ; son invocation ne fabrique ni propriété, ni permission, ni preuve

#### Scenario: Résolution et nettoyage
- **WHEN** la correction est qualifiée, livrée et activée
- **THEN** le retour vérifié du déclarant reste requis et aucune purge globale n'est autorisée par la seule invocation corrective

### Requirement: Correctifs CCAB agnostiques

Chaque correctif CCAB SHALL rétablir le comportement dans le mécanisme commun à tous les projets, changes et RUN concernés. Sa qualification SHALL couvrir le scénario signalé et au moins un autre contexte pertinent. Les identifiants, chemins, versions et particularités du RUN déclarant SHALL rester des données de qualification.

#### Scenario: Même défaut dans deux contextes

- **WHEN** un incident est reproduit sur le RUN déclarant puis dans un autre contexte pertinent
- **THEN** le même mécanisme corrigé satisfait le comportement attendu dans les deux contextes.

### Requirement: Correctifs CCAB résilients

Chaque correctif CCAB SHALL préserver l'état attesté, les reçus et leur provenance lors d'une interruption ou d'un échec partiel. Une reprise SHALL continuer depuis le dernier état prouvé. Un effet `UNKNOWN` SHALL conserver son reçu et ses protections jusqu'à sa réconciliation sur preuves et SHALL NOT être rejoué.

#### Scenario: Interruption après un effet partiel

- **WHEN** une opération reprend après une interruption alors qu'un effet est attesté et qu'un autre est `UNKNOWN`
- **THEN** CAB conserve les reçus initiaux, préserve l'effet attesté et réconcilie l'effet incertain avant toute reprise qui en dépend.

### Requirement: Correctifs CCAB idempotents

Pour les opérations à effet concernées par le correctif, une demande répétée avec le même identifiant stable et la même intention SHALL retrouver l'opération existante et son reçu, y compris si la réponse a été perdue ou si plusieurs appels arrivent simultanément. Le même identifiant pour une intention différente SHALL être refusé avec un motif explicite. Les répétitions SHALL NOT dupliquer les effets.

#### Scenario: Réponse perdue et appels concurrents

- **WHEN** une réponse est perdue et que la même demande est renouvelée, y compris en concurrence
- **THEN** CAB retourne le suivi de la même opération et de son reçu et un seul effet est exécuté.

#### Scenario: Identifiant réutilisé avec une intention différente

- **WHEN** une demande réutilise un identifiant existant avec une intention différente
- **THEN** CAB refuse la demande avec le motif de divergence et préserve le reçu initial.

### Requirement: Correctifs CCAB autonomes pour CAB et le LLM

CAB SHALL effectuer les vérifications, transitions et reprises déterministes autorisées et exposer l'état observé, son motif, les preuves et les actions admissibles. Le LLM SHALL poursuivre le traitement dans le mandat acquis jusqu'au résultat vérifié ou à un blocage précis. Une sollicitation du développeur SHALL correspondre à une décision nécessaire ou à un acte hors mandat.

#### Scenario: Reprise déterministe autorisée

- **WHEN** les preuves et le mandat rendent une reprise admissible
- **THEN** CAB expose le résultat ou l'action autorisée et le LLM poursuit le traitement sans demander une nouvelle confirmation générique.

### Requirement: Correctifs CCAB permissifs

Chaque correctif CCAB SHALL accepter les variantes conformes, y compris les états historiques compatibles, et permettre les actions indépendantes dont les préconditions sont satisfaites. CAB SHALL identifier la condition qui suspend une action et SHALL appliquer ses contrôles d'identité, de droits, de concurrence et d'effets incertains à l'action concernée.

#### Scenario: État historique compatible et action dépendante suspendue

- **WHEN** un état historique satisfait le contrat et qu'une autre action attend une preuve
- **THEN** le traitement compatible et les actions indépendantes admissibles progressent, et CAB indique la preuve attendue pour l'action suspendue.
