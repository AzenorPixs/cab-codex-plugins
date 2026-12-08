## ADDED Requirements

### Requirement: Consultation depuis un chat Codex autorisé
CAB MUST vérifier à chaque consultation le droit administratif révocable du compte Codex authentifié sur le projet `READY` et la concordance du chat natif avec sa racine. Le MCP partagé MUST identifier le chat par le contexte natif de l’appel. Le droit MUST permettre uniquement la résolution de prompts et la lecture des métadonnées du projet.

#### Scenario: Consulter depuis un nouveau chat
- **WHEN** un compte Codex autorisé ouvre un chat à la racine d’un projet `READY` créé dans l’interface CAB
- **THEN** la résolution de DOP et la lecture MCP ciblent ce projet sans nouvelle approbation par chat
- **AND** la résolution retourne `run: null`
- **AND** les rattachements permanents et les droits de travail restent inchangés

#### Scenario: Refuser un contexte hors périmètre
- **WHEN** le projet est inconnu, hors `READY`, sans droit de consultation ou divergent du chat, ou que la liaison MCP partagée ne prouve pas le contexte natif
- **THEN** CAB refuse et indique l’autorisation ou le contexte requis sans identifier un projet que l’appelant n’est pas autorisé à voir

#### Scenario: Révoquer une autorisation
- **WHEN** l’autorisation de consultation est retirée ou le compte est désactivé
- **THEN** le prochain appel ne peut plus utiliser cette autorisation
