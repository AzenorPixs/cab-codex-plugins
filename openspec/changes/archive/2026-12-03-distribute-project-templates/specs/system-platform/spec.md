## ADDED Requirements

### Requirement: Distribution Debian des modèles de projet

Le paquet Debian CAB MUST fournir les quatre modèles du projet `template` à partir de leurs copies versionnées dans `integrations/templates/`. Il MUST les installer dans `/usr/share/cab/templates/` sous leurs noms d'origine et avec leur contenu intact.

#### Scenario: Installation du paquet CAB

- **WHEN** le paquet Debian CAB est installé ou mis à jour
- **THEN** `AGENTS.md`, `CODING_RULES.md`, `DEVOPS.md` et `.gitignore` sont lisibles dans `/usr/share/cab/templates/`
- **AND** les répertoires `/usr/share/cab/prompts/` et `/usr/share/cab/mandats/` conservent leurs emplacements.
