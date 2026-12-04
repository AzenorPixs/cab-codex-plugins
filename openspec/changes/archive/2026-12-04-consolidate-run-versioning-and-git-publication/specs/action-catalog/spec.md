## MODIFIED Requirements

### Requirement: Distribution du mandat NV

CAB MUST distribuer NV, GIT et GITF comme mandats de RUN. Le protocole CAB MUST porter
les règles de versionnage. Les prompts de codage MAY y renvoyer et les
autres prompts MUST conserver leurs rôles documentaires propres.

#### Scenario: Mise à jour du catalogue existant
- **WHEN** CAB charge un paquet qui introduit NV
- **THEN** son catalogue présente NV et actualise les révisions d'origine concernées sans écraser un contenu personnalisé.

#### Scenario: Mise à niveau du catalogue existant
- **WHEN** CAB charge un paquet contenant les deux mandats
- **THEN** le catalogue expose GIT et GITF avec leurs périmètres et conserve les actions personnalisées.

## REMOVED Requirements

### Requirement: Distribution des mandats Git

**Reason**: La distribution et le scénario GIT/GITF rejoignent « Distribution du mandat NV ».
**Migration**: Le catalogue et les contenus personnalisés restent préservés.
