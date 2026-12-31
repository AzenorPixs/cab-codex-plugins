# resource-reservations Specification

## Purpose

Définir la durée, le renouvellement et la restitution des ressources réservées par les sessions CAB, ainsi que leur consultation dans le menu Projet.

## Requirements

### Requirement: Registre des réservations actives

CAB MUST inscrire chaque réservation de fichier, ressource logique, Docker, LXC ou navigateur dans une table PostgreSQL commune. Un bail MUST durer 300 secondes après acquisition ou renouvellement accepté. Une session MUST renouveler à 240 secondes tant que le bail est nécessaire. Chaque renouvellement distinct MUST incrémenter le compteur une fois.

#### Scenario: Attribution et restitution selon le profil

- **WHEN** une session acquiert une réservation avant usage
- **THEN** le profil par tentative la rattache au RUN et à sa tentative
- **AND** les profils historiques restituent à la fin de l’usage

#### Scenario: Renouvellement concurrent et répété

- **WHEN** la session propriétaire renouvelle un bail courant puis retransmet la même demande
- **THEN** CAB enregistre une nouvelle échéance avec un seul incrément et restitue le même reçu

#### Scenario: Dernière session arrêtée

- **WHEN** aucune session n’a renouvelé ou acquis de bail depuis 300 secondes
- **THEN** aucune réservation active ne subsiste et un éventuel effet non terminé reste protégé par sa preuve opérationnelle

### Requirement: Avis et restitution

CAB MUST surveiller les baux à la seconde et appliquer l’échéance à tout nouvel usage. Un effet non terminé ou indéterminé MUST rester protégé jusqu’à réconciliation. CAB MUST auditer les restitutions de frontière sans notification de libération.

#### Scenario: Avis hors frontière

- **WHEN** le propriétaire est joignable
- **THEN** CAB l’avertit 60 secondes avant l’échéance d’un fichier et 30 secondes avant celle d’une autre ressource
- **AND** CAB adresse un avis à la restitution effective hors frontière automatique

#### Scenario: Expiration pendant une opération

- **WHEN** le bail expire alors que l’opération précédente est encore active
- **THEN** CAB retire le bail du registre actif et empêche une acquisition incompatible jusqu’à la fin vérifiée de l’opération

#### Scenario: Restitution à une frontière

- **WHEN** CAB termine la tentative sortante après vérification de ses effets
- **THEN** il retire immédiatement ses baux de la projection et enregistre la restitution pour l’audit
- **AND** il n’émet aucun avis de libération

### Requirement: Page Projet Réservations

CAB MUST présenter les réservations autorisées dans `/projects/reservations` via Electric, avec session, change, type, compteur, début, échéance et description. CAB MUST donner accès à un aperçu texte par chemin réservé et contrôler l’autorité, le bail actif et la version de contenu lors d’une édition.

#### Scenario: Mise à jour distante

- **WHEN** la session renouvelle un bail
- **THEN** l’interface affiche le compteur et la nouvelle échéance sans rechargement

### Requirement: Reprise d’une écriture après expiration du bail

CAB MUST renouveler le bail d’une écriture vérifiée et consigner l’état du fichier à l’expiration. Le propriétaire MUST pouvoir reprendre la même étape du même RUN avec un lot de chemins ajustable. CAB MUST acquérir le nouveau lot ensemble et vérifier les écritures à partir de nouvelles empreintes. Les autorisations, la frontière Git et les protections des effets incertains MUST être préservées.

#### Scenario: Écriture interrompue en Implémentation

- **WHEN** la réservation expire avant le constat de fin d’écriture
- **THEN** CAB conserve un état de reprise et l’empreinte observée
- **AND** le propriétaire reprend la même étape, le même RUN et le même index à l’aide de nouvelles réservations

#### Scenario: Modification concurrente

- **WHEN** l’index ou la branche a changé depuis le constat d’expiration, ou un autre RUN détient un chemin demandé
- **THEN** CAB refuse la reprise avec un diagnostic précis et préserve les fichiers

#### Scenario: Effet incertain à l’expiration

- **WHEN** CAB ne peut pas exclure un effet non résolu
- **THEN** CAB préserve la réservation protégée et attend la réconciliation

#### Scenario: Empreinte de fichier modifiée après restitution

- **WHEN** un fichier demandé a changé depuis le constat d’expiration et que la frontière Git est restée identique
- **THEN** CAB repart de l’état observé lors de la nouvelle acquisition
- **AND** CAB exige une nouvelle preuve d’écriture de la tentative

#### Scenario: Lot de fichiers révisé pendant l’étape

- **WHEN** le propriétaire redemande une partie des chemins précédents, en ajoute ou les remplace
- **THEN** CAB vérifie les autorisations et les conflits des chemins demandés
- **AND** CAB laisse les fichiers retirés en l’état sans valider leurs écritures expirées

### Requirement: Réconciliation d’un bail expiré après avance Git

CAB MUST proposer une reprise du même RUN sur un aperçu liant le constat du
bail, le RUN, les chemins, la branche et les index aux preuves courantes. CAB
MUST contrôler ces preuves sous verrou à l’application puis à l’ouverture du
passage indiqué, conserver les reçus et refuser les effets non résolus.

#### Scenario: Avance compatible

- **WHEN** la référence courante descend de la référence observée et toutes les écritures concernées restent prouvées et compatibles
- **THEN** CAB MUST autoriser une nouvelle tentative au passage proposé du même RUN.

#### Scenario: Divergence

- **WHEN** un aperçu a changé, un chemin est réservé par un tiers, un effet est indéterminé ou une écriture recouvre une modification incompatible
- **THEN** CAB MUST refuser l’application ou la transition et préserver les preuves.

### Requirement: Échéance d’une lecture du connecteur

Le relais CAB MUST distinguer les lectures reconnues des appels qui peuvent modifier un état. Une lecture expirée MUST recevoir une réponse terminale et cesser de bloquer la reconnexion. Sa réponse tardive MUST être écartée. Les mutations et les méthodes inconnues MUST conserver leurs protections.

#### Scenario: Lecture de reçu expirée
- **WHEN** la lecture du reçu de livraison dépasse son échéance dans le relais
- **THEN** CAB la termine sans la rejouer et peut reconnecter un relais redevenu libre

#### Scenario: Appel à effet en cours
- **WHEN** un appel susceptible de produire un effet reste ouvert
- **THEN** CAB conserve sa protection indépendamment de l’expiration d’une lecture

### Requirement: Reprise d’un bail navigateur local de passage

CAB MUST permettre la restitution d’un bail navigateur local si les reçus du même passage, l’arrêt de l’exécuteur isolé et le nettoyage de l’atelier sont vérifiés. CAB MUST lier son reçu à l’identité du bail et refuser une preuve devenue périmée.

#### Scenario: Reprendre une restitution locale

- **WHEN** la dernière utilisation du navigateur est attestée et son atelier est propre
- **THEN** CAB restitue le bail du passage et conserve le reçu de reprise pour la même demande

#### Scenario: Protéger un usage non réconcilié

- **WHEN** une opération est active ou indéterminée, ou une identité observée diverge
- **THEN** CAB conserve le bail et les reçus existants

#### Scenario: Restituer les navigateurs d’une recette TED concurrente

- **WHEN** la recette locale atteste la même empreinte de candidat TED que la requête native du RUN et les preuves d’arrêt, d’identité et de propreté habituelles restent vérifiables
- **THEN** CAB MUST restituer les seuls baux corrélés à cette opération et conserver le reçu de reprise
- **AND** CAB MUST refuser une empreinte manquante ou divergente

### Requirement: Restitution d’un bail navigateur sur preuve du banc Docker

CAB MUST identifier chaque bail navigateur déclaré dans la recette Docker autorisée par le banc, le RUN, le passage, l’opération et son fencing. Il MUST restituer uniquement sur preuve de nettoyage et de vérification corrélée, ou sur un refus attesté avant effet.

#### Scenario: Effet incertain ou preuve divergente

- **WHEN** la recette expire, sa réponse est perdue ou le reçu diverge
- **THEN** CAB conserve les baux tant que le même effet ne peut pas être réconcilié
- **AND** la lecture du reçu durable ne redémarre pas la recette
