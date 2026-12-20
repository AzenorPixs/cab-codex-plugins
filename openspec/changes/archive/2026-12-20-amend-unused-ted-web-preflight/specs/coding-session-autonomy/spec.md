## ADDED Requirements

### Requirement: Compléter un prévol Web TED avant tout effet

CAB MUST permettre à l’autorité du RUN de compléter un prévol Web TED actif et inutilisé avec des fichiers déjà cadrés, avec ou sans ajout d’un contrôleur d’état admissible. À version et déploiement identiques, CAB MUST utiliser la validation initiale du périmètre et MUST NOT demander de nouvel accord au développeur.

#### Scenario: Prévol initial incomplet

- **GIVEN** un prévol Web actif protège une cible vérifiée et aucune opération du change n’a commencé
- **WHEN** l’autorité du RUN présente l’empreinte du prévol et les chemins cadrés manquants
- **THEN** CAB MUST qualifier un candidat séparé, vérifier le consommateur, les préimages et le point de restauration, puis enregistrer le nouveau reçu sur le même RUN
- **AND** CAB MUST préserver le reçu précédent et le déploiement en service.

#### Scenario: Ajouter le runtime au Web

- **WHEN** le périmètre existant inclut un runtime et le contrôleur d’état vérifié correspond au même déploiement
- **THEN** CAB MUST permettre de réunir le Web et le runtime dans ce nouveau prévol sans nouvelle autorisation du développeur.

#### Scenario: Refus et reprise idempotente

- **WHEN** l’empreinte est périmée, une édition ou une opération a commencé, un candidat de bascule existe, un effet est indéterminé ou un chemin sort du cadrage
- **THEN** CAB MUST refuser l’amendement et préserver le prévol existant
- **AND** une demande identique déjà admise MUST restituer son reçu et un identifiant utilisé pour une intention différente MUST être refusé.
