## MODIFIED Requirements

### Requirement: Consultation depuis un chat Codex autorisé

La résolution d’un prompt du catalogue standard et la lecture MCP des métadonnées MUST être possibles sans rattachement ni grant lorsque le profil Codex est actif et authentifié, que le projet est enregistré et `READY`, et que le chat natif correspond à la racine canonique du projet. Dans cette voie, le MCP MUST identifier le chat par le contexte natif de l’appel. CAB MUST NOT déduire la racine du chat des paramètres de la requête.

#### Scenario: Consulter depuis un nouveau chat

- **WHEN** un profil Codex actif et authentifié ouvre un chat à la racine canonique d’un projet historique ou nouvellement créé en état `READY`
- **THEN** un prompt actif se résout en mode direct ou piloté avec son texte, sa version, son SHA-256 et ses métadonnées d’exécution, et la lecture MCP retourne les métadonnées du projet
- **AND** l’accès ne dépend ni de l’association Web–Codex, ni du créateur Web, ni d’un rattachement ou d’un grant
- **AND** ces appels ne créent ni RUN, ni rattachement, ni association, ni autorisation

#### Scenario: Observer l’état depuis le chat du projet

- **GIVEN** un profil Codex actif et authentifié sans rattachement, grant ni association Web–Codex ouvre un chat à la racine canonique d’un projet `READY`
- **WHEN** il appelle l’observation par CLI natif ou MCP avec l’identifiant interne du projet
- **THEN** CAB MUST appliquer le même contrôle de consultation et vérifier le connecteur pour le MCP
- **AND** CAB retourne le contrat d’observation existant, y compris si l’état déclaré est absent ou si les preuves sont insuffisantes
- **AND** CAB respecte `include_lower` et les contrôles d’initialisation et de transition restent applicables à leurs propres appels

#### Scenario: Refuser un contexte hors périmètre

- **WHEN** le profil est inactif ou non authentifié, le projet est inconnu ou hors `READY`, ou que le contexte natif requis est absent, non vérifiable ou divergent de la racine canonique, ou que le connecteur MCP applicable est invalide
- **THEN** CAB refuse la consultation même si la requête indique la bonne racine ou le bon identifiant

#### Scenario: Révoquer une autorisation

- **WHEN** un droit de consultation est retiré ou le compte est désactivé
- **THEN** la révocation s’applique aux opérations qui utilisent ce droit et la désactivation empêche toute consultation par le compte

#### Scenario: Isoler la consultation des opérations à effet

- **WHEN** un profil sans droits de travail peut résoudre un prompt et lire les métadonnées du projet
- **THEN** les contrôles existants continuent de s’appliquer à l’ouverture et à la reprise d’un RUN, à l’ajout et à l’activation d’un mandat, aux écritures, à la publication et aux opérations hôte
- **AND** la consultation du catalogue des mandats conserve ses propres règles
