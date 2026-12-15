## ADDED Requirements

### Requirement: Export des modèles de projet

CAB MUST proposer l’export des modèles à l’administrateur. La case Modèles MUST suivre Mandats dans le formulaire d’export. Le champ de destination dédié MUST apparaître sous le libellé « Dossier de destination des Modèles ». Une liste déroulante MUST proposer « Tous les modèles » et chacun des sept fichiers exportables. CAB MUST exclure LICENSE du sélecteur et refuser son export.

#### Scenario: Exporter un modèle

- **WHEN** l’administrateur sélectionne Modèles et choisit un document dans la liste
- **THEN** l’aperçu et l’application concernent uniquement ce document pour cette famille

#### Scenario: Exporter tous les modèles

- **WHEN** l’administrateur sélectionne « Tous les modèles »
- **THEN** CAB planifie l’export de AGENTS.md, BUILD.md, CODING_RULES.md, DEVOPS.md, README.md, TECHNICAL.md et .gitignore selon les différences de destination
- **AND** CAB utilise le texte courant des modèles personnalisés et le contenu initial des autres modèles
- **AND** l’export ne contient pas LICENSE

#### Scenario: Demande directe de licence

- **WHEN** une demande d’export sélectionne LICENSE
- **THEN** CAB refuse la demande avant toute écriture
