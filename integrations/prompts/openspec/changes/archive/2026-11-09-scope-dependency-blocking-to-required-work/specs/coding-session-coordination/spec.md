## ADDED Requirements

### Requirement: Blocage limité aux opérations consommatrices

SCM/SCMP, CISM/CISMP, ISM/ISMP, SPCM/SPCMP, ACSP, ACL et RDB MUST qualifier
les dépendances par tâche ou partie utile, opération et phase (conception,
réalisation, tests locaux, intégration, validation finale), avec élément requis,
condition et preuves. Ils MUST NOT déduire un blocage global du seul état du
fournisseur ou d'une relation entre changes. Une inconnue MUST rester locale
aux opérations concernées ; les droits propres à chaque prompt MUST être préservés.

#### Scenario: Fournisseur ouvert et contrat utilisable
- **WHEN** le change fournisseur reste ouvert mais que le contrat nécessaire à la réalisation locale est validé et utilisable
- **THEN** la sélection et la réalisation autorisées peuvent avancer sur les opérations dont les prérequis sont établis
- **AND** les opérations exigeant le fournisseur réel restent en attente.

#### Scenario: Dépendance transitive sans effet local
- **WHEN** une chaîne de changes mentionne une dépendance dont aucun élément n'est requis par l'opération envisagée
- **THEN** cette chaîne seule ne bloque pas cette opération.

#### Scenario: Condition essentielle inconnue
- **WHEN** une condition essentielle à une opération ne peut pas être vérifiée
- **THEN** cette opération reste non vérifiable et les autres opérations autorisées dont les prérequis sont établis peuvent avancer.

### Requirement: Développement local sur contrat validé

Dans un mandat autorisé, la session MUST poursuivre code et tests locaux utiles
sur interfaces, schémas et comportements validés, avec ressources disponibles,
même si l'intégration attend le fournisseur réel. Elle MAY utiliser doubles
ou fixtures conformes aux seuls contrôles locaux qui le permettent. Elle MUST
NOT inventer un contrat métier, remplacer un propriétaire requis, contourner
la production ou simuler une permission. Les preuves MUST distinguer les phases.

#### Scenario: Client API avant disponibilité du service
- **WHEN** un contrat API validé définit les entrées, sorties et erreurs et que le service réel est indisponible
- **THEN** le client et ses contrôles locaux conformes peuvent être réalisés avec des doubles
- **AND** les contrôles d'intégration réels restent non exécutés ou indisponibles.

#### Scenario: Contrat public à inventer
- **WHEN** coder exige de choisir un comportement métier ou un schéma public non validé
- **THEN** la session propose la décision nécessaire et attend sa validation pour cette opération sans fabriquer de contrat.

#### Scenario: Permission ou réservation absente
- **WHEN** une opération nécessite une permission non accordée ou une ressource exclusivement réservée
- **THEN** un double de test ne lève pas cette barrière et seuls les autres travaux autorisés peuvent avancer.

### Requirement: Démonstration avant blocage global et preuves partielles

Avant exclusion, blocage global, pause ou arrêt pour dépendance, la session MUST
examiner tâches restantes, parties utiles, prérequis internes autorisés et
contrôles locaux. Elle MUST justifier qu'aucune opération utile ne peut avancer ;
une investigation incomplète MUST rester non vérifiable. ACL et RDB MUST
réévaluer l'effet du blocage même si la dépendance reste non satisfaite.
Les décisions terminales propres au prompt MUST rester applicables.

#### Scenario: Tâche incluant réalisation et intégration
- **WHEN** la partie locale est réalisée et testée mais que les critères de la tâche incluent une intégration indisponible
- **THEN** la réalisation partielle et ses preuves sont conservées et la tâche reste ouverte sans arrêt des autres opérations réalisables.

#### Scenario: Reprise sans changement du fournisseur
- **WHEN** un bilan historique invoque un fournisseur absent mais qu'une partie locale sur contrat validé est désormais établie réalisable
- **THEN** RDB et ACL peuvent qualifier le change partiellement réalisable sans déclarer la dépendance satisfaite ni lancer une reprise.

#### Scenario: Aucun travail utile restant
- **WHEN** toutes les parties utiles et tous les prérequis internes autorisés ont été examinés et qu'aucune opération restante ne peut avancer
- **THEN** la session documente les preuves par opération et applique la décision de blocage, pause ou arrêt prévue par son propre contrat sans déclarer une réussite globale.

### Requirement: Critères et droits préservés lors du découpage

La session MUST conserver les identifiants, critères et preuves des tâches.
Une partie réalisée MUST NOT suffire à cocher une tâche globale incomplète.
Tout amendement OpenSpec MUST respecter les autorisations applicables sans
réduire les exigences. Les bilans MUST distinguer réalisé et testé localement,
intégration en attente et validation finale en attente, avec solutions examinées.
Une analyse ACL, RDB ou SPCM MUST NOT autoriser une implémentation.

#### Scenario: Découpage nécessitant un amendement OpenSpec
- **WHEN** la partie réalisable demande de modifier une tâche ou une spécification
- **THEN** l'amendement attend l'autorisation applicable et conserve les exigences, identifiants et preuves historiques.

#### Scenario: Diagnostic sans droit d'écriture
- **WHEN** RDB identifie une réalisation locale possible
- **THEN** il restitue la proposition et ses conditions sans écrire ni lancer de session.

## MODIFIED Requirements

### Requirement: Sélection d’une unité réellement développable

CISM et CISMP MUST identifier avant sélection tâches ou parties utiles, livrable,
fichiers, critères locaux, contrôles exécutables et prérequis de ces opérations.
Ils MUST privilégier le code utile et les prérequis débloquants réalisables avant
un audit isolé. Ils MUST distinguer réalisation locale, conception à proposer,
décision développeur et intégration différée ; une réalisation locale et une
intégration indisponible MAY coexister pour une même tâche.

#### Scenario: Audit disponible et code réalisable ailleurs
- **WHEN** un candidat ne permet qu’un audit et un autre offre une unité de code réalisable compatible avec le mandat
- **THEN** la sélection privilégie l’unité de code et explique son périmètre et ses contrôles.

#### Scenario: Aucun développement établi
- **WHEN** seul un travail préparatoire est établi après examen ciblé des candidats pertinents
- **THEN** la session l’annonce explicitement et identifie les décisions ou prérequis empêchant le développement sans présenter l’audit comme une réalisation.

#### Scenario: Partie locale utile avant intégration
- **WHEN** une tâche exige une intégration future mais possède une partie locale utile sur contrat validé dont les prérequis sont établis
- **THEN** cette partie est admissible pour un mandat de développement sans exiger la disponibilité finale du fournisseur.
