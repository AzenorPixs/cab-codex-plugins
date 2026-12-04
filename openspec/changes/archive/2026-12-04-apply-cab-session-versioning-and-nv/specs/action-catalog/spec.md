## ADDED Requirements

### Requirement: Distribution du mandat NV

CAB MUST distribuer NV comme mandat de RUN. Le protocole CAB MUST porter
les règles de versionnage. Les prompts de codage MAY y renvoyer et les
autres prompts MUST conserver leurs rôles documentaires propres.

#### Scenario: Mise à jour du catalogue existant
- **WHEN** CAB charge un paquet qui introduit NV
- **THEN** son catalogue présente NV et actualise les révisions d'origine concernées sans écraser un contenu personnalisé.
