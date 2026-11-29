## ADDED Requirements

### Requirement: Projection sans verrou fort sur les identités de session

CAB MUST sérialiser les modifications de la projection des mesures. Ses verrous sur les lignes de session et de RUN MUST rester compatibles avec les verrous de référence étrangère PostgreSQL.

#### Scenario: Enregistrement concurrent de la projection et de l’étape

- **WHEN** une projection détient un verrou d’écriture sur une session ou un RUN
- **THEN** une transaction concurrente peut y établir une référence étrangère
- **AND** les autres écritures des mêmes valeurs restent sérialisées.

### Requirement: Préservation du résultat d’un contrôle local démarré

Un échec PostgreSQL pendant l’enregistrement du démarrage d’un contrôle local MUST laisser le collecteur attendre l’exécuteur et préserver le résultat réellement observé.

#### Scenario: Erreur SQL après lancement

- **WHEN** le processus existe et que l’enregistrement de sa trace de démarrage échoue
- **THEN** CAB conserve le diagnostic et enregistre le code de sortie et la sortie réellement observés dans le reçu de la même demande
- **AND** CAB ne relance pas le contrôle.

### Requirement: Réconciliation d’un contrôle d’archivage après redémarrage

CAB MUST pouvoir constater, sur autorisation administrative, l’arrêt sans résultat d’un contrôle local d’archivage enregistré en UNKNOWN après une erreur PostgreSQL.

#### Scenario: Exécuteur d’un démarrage antérieur

- **WHEN** le RUN, la tentative, la commande, les empreintes et l’identité de l’exécuteur sont vérifiés et que le noyau a redémarré
- **THEN** CAB conserve le reçu et son empreinte, puis enregistre un constat distinct d’arrêt avec résultat indisponible
- **AND** une nouvelle vérification est nécessaire sur la révision applicable.

#### Scenario: Preuve insuffisante ou autre effet actif

- **WHEN** une identité diverge, le noyau est le même, un reçu attend sa récupération ou une autre opération est encore active
- **THEN** CAB conserve la protection du résultat.
