## ADDED Requirements

### Requirement: Reprendre un plan PostgreSQL TED dont une ressource manque au cadrage

Lorsque la migration PostgreSQL additive et réversible est déjà cadrée et éditée dans un candidat TED Web actif, CAB MUST permettre à l’autorité native habilitée du RUN d’ajouter les seules ressources PostgreSQL dérivées du plan avec une autorisation explicite. CAB MUST effectuer le contrôle avant la préparation de la bascule et conserver le RUN, le candidat, les mandats et les preuves déjà acquises.

#### Scenario: Amendement avant application

- **GIVEN** la migration et l’empreinte du candidat sont vérifiées, et aucune opération du change ni effet de déploiement n’est émis
- **WHEN** la demande autorisée fournit le plan et l’empreinte courante
- **THEN** CAB MUST ajouter les clés manquantes de façon atomique et produire un reçu
- **AND** la réservation de ces clés reste soumise aux contrôles de concurrence du RUN

#### Scenario: Réponse perdue ou effet protégé

- **WHEN** une demande déjà admise est présentée avec la même identité et la même intention
- **THEN** CAB MUST restituer son reçu sans ajouter de nouveau droit
- **AND** une intention divergente, une empreinte périmée ou un effet émis ou incertain MUST laisser le cadrage intact
