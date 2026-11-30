## MODIFIED Requirements

### Requirement: Navigation et composition du catalogue Actions

La barre principale MUST présenter Actions avant Administration. La page Actions MUST reprendre la disposition de Projets, avec le titre Actions et le bouton + à gauche et le menu Accueil, Mandats, Prompts dans cet ordre dans le corps. Les listes MUST utiliser les tableaux usuels de CAB. Un lancement depuis Actions MUST sélectionner un ou plusieurs prompts et peut sélectionner des mandats autorisés.

#### Scenario: Conservation des révisions

- **WHEN** le RUN est cadré avec les actions sélectionnées
- **THEN** CAB conserve les contenus et empreintes effectivement retenus

#### Scenario: Consulter une fiche

- **WHEN** le développeur clique sur le code d’un prompt ou d’un mandat
- **THEN** CAB ouvre sa fiche à une URL anglaise sous /actions/prompts ou /actions/mandates

#### Scenario: Créer une action

- **WHEN** le développeur ouvre le bouton +
- **THEN** CAB ouvre /actions/add et propose la création d’un prompt ou d’un mandat
- **AND** la création réussie ouvre la fiche de l’action

## ADDED Requirements

### Requirement: Version Markdown projetée et diffusée

CAB MUST stocker la version du Markdown actif dans PostgreSQL pour chaque action et afficher la colonne Version dans les deux tableaux. Une version absente MUST être affichée par un tiret. CAB MUST diffuser les modifications de version par Electric et préserver le Markdown actif comme source de vérité.

#### Scenario: Modification de la version d’un document actif

- **WHEN** CAB projette une nouvelle version déclarée par le fichier Markdown
- **THEN** PostgreSQL enregistre la version et Electric l’actualise dans le tableau ouvert
