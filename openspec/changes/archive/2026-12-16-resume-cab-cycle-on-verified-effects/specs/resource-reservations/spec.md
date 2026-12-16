## ADDED Requirements

### Requirement: Échéance d’une lecture du connecteur

Le relais CAB MUST distinguer les lectures reconnues des appels qui peuvent modifier un état. Une lecture expirée MUST recevoir une réponse terminale et cesser de bloquer la reconnexion. Sa réponse tardive MUST être écartée. Les mutations et les méthodes inconnues MUST conserver leurs protections.

#### Scenario: Lecture de reçu expirée
- **WHEN** la lecture du reçu de livraison dépasse son échéance dans le relais
- **THEN** CAB la termine sans la rejouer et peut reconnecter un relais redevenu libre

#### Scenario: Appel à effet en cours
- **WHEN** un appel susceptible de produire un effet reste ouvert
- **THEN** CAB conserve sa protection indépendamment de l’expiration d’une lecture
