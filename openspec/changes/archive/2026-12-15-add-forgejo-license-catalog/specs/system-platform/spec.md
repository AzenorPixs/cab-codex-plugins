## MODIFIED Requirements

### Requirement: Espace Modèles
CAB MUST proposer Modèles vers `/templates` entre DevOps et Projets. La page MUST reprendre la disposition de Projets, avec une colonne gauche sans bouton d’ajout. La colonne MUST lister AGENTS.md, BUILD.md, CODING_RULES.md, DEVOPS.md, Licences, README.md, TECHNICAL.md et .gitignore dans cet ordre. Le menu horizontal MUST commencer par une Maison vers `/templates`.

#### Scenario: Accueil et navigation
- **WHEN** l’utilisateur ouvre `/templates`
- **THEN** la Maison est le seul lien horizontal
- **AND** les huit liens latéraux ouvrent leur fiche, y compris après un rechargement direct

#### Scenario: Fiches simples
- **WHEN** l’utilisateur ouvre BUILD.md, README.md ou TECHNICAL.md
- **THEN** la fiche conserve la colonne gauche, affiche le nom du fichier et le lien Maison

#### Scenario: Accès aux licences
- **WHEN** l’utilisateur sélectionne Licences dans la colonne latérale ou le tableau Modèles, ou charge directement `/templates/licenses`
- **THEN** la fiche Licences s’affiche dans l’espace Modèles
- **AND** un accès à `/templates/license` redirige vers `/templates/licenses`

## ADDED Requirements

### Requirement: Catalogue des licences Forgejo
CAB MUST fournir un fichier Markdown versionné par licence du catalogue standard Forgejo retenu. Les fichiers MUST se trouver sous `integrations/templates/licences/` dans les sources et être distribués avec le paquet CAB. Le catalogue et les textes MUST être accessibles au portail authentifié depuis les ressources locales.

#### Scenario: Affichage de la liste des licences
- **WHEN** l’utilisateur ouvre la fiche Licences
- **THEN** un titre « Licences », de la taille de « Registre des Incidents », précède la liste
- **AND** un bouton par licence affiche son nom sans l’extension `.md`, dans l’ordre alphabétique
- **AND** les boutons suivent la largeur de leurs libellés et passent à la ligne sans défilement horizontal

#### Scenario: Consultation d’une licence
- **WHEN** l’utilisateur active le bouton d’une licence au clavier ou à la souris
- **THEN** un overview charge et affiche le Markdown intégral de cette licence en lecture seule
- **AND** la fermeture de l’overview renvoie le focus au bouton de la licence
