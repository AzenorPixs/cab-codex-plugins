## MODIFIED Requirements

### Requirement: Espace DevOps

L’espace DevOps MUST reprendre la disposition de Projets, avec une colonne gauche sans bouton d’ajout et un menu horizontal. Sa colonne gauche MUST proposer Base de Données, Docker, Frameworks, Langages, Projets, Système et Tests, dans cet ordre et avec un lien par rubrique. Le menu horizontal MUST commencer par une icône Maison accessible qui ouvre /devops, sauf dans le menu Paquets où elle ouvre `/devops/system/packages`. Sur /devops, la Maison MUST être l’unique entrée horizontale.

#### Scenario: Accueil DevOps
- **WHEN** l’utilisateur ouvre /devops
- **THEN** la colonne affiche les sept rubriques sans bouton d’ajout et le menu horizontal affiche uniquement la Maison

#### Scenario: Langages et retour
- **WHEN** l’utilisateur active Langages ou ouvre directement /devops/languages
- **THEN** la colonne conserve les mêmes entrées et le menu horizontal affiche Maison, Go, Java, Node, Python, Rust dans cet ordre
- **AND** chaque langage ouvre sa sous-page avec le même menu horizontal et la même colonne
- **AND** la Maison ramène à /devops

#### Scenario: Navigation par rubrique
- **WHEN** l’utilisateur active Base de Données, Docker, Frameworks ou Tests
- **THEN** la rubrique correspondante s’ouvre et conserve la même colonne et le lien Maison

#### Scenario: Ouvrir les paquets système
- **WHEN** l’utilisateur active Système ou ouvre directement `/devops/system`
- **THEN** le menu horizontal propose Maison puis Paquets, qui ouvre `/devops/system/packages`

#### Scenario: Naviguer dans les paquets
- **WHEN** l’utilisateur ouvre Paquets ou accède directement à un inventaire de paquets
- **THEN** les liens APT, Github et Flatpak s’affichent dans cet ordre et pointent vers `/devops/system/packages/apt`, `/devops/system/packages/github` et `/devops/flatpak/packages/flatpak`
- **AND** la rubrique Système et le lien de la source courante indiquent la sélection

#### Scenario: Revenir à l’accueil Paquets
- **WHEN** l’utilisateur active Maison sur l’accueil Paquets ou dans un catalogue APT, Github ou Flatpak
- **THEN** le portail affiche `/devops/system/packages` avec Maison sélectionnée

#### Scenario: Accéder directement à Flatpak
- **WHEN** l’utilisateur ouvre `/devops/flatpak`
- **THEN** le portail ouvre `/devops/flatpak/packages/flatpak` avec la même navigation que dans Paquets

#### Scenario: Ouvrir les réglages des projets

- **WHEN** un utilisateur active Projets dans le menu DevOps ou ouvre directement `/devops/projects`
- **THEN** la rubrique Projets indique la sélection et le menu horizontal conserve la Maison vers `/devops`
- **AND** les administrateurs accèdent aux réglages POSIX, à leur réactualisation et à la licence par défaut avec les contrôles d’accès existants
- **AND** la page MUST NOT afficher les sections « Associations Web–Codex » et « Projets à résoudre »

#### Scenario: Suivre un ancien lien vers les réglages des projets

- **WHEN** un utilisateur ouvre `/administration/projects`
- **THEN** le portail redirige vers `/devops/projects`

## ADDED Requirements

### Requirement: Édition des métadonnées des catalogues de paquets DevOps

CAB MUST permettre à un administrateur d’éditer les métadonnées d’une entrée APT, Github ou Flatpak depuis l’action Éditer du tableau. L’identifiant du paquet reste stable. Les écritures MUST vérifier les droits et la révision des métadonnées.

#### Scenario: Ouvrir la fiche du paquet

- **WHEN** un administrateur active Éditer
- **THEN** la fiche du paquet affiche ses métadonnées courantes et son identifiant en lecture seule
- **AND** l’administrateur peut annuler sans écrire

#### Scenario: Valider les champs propres au catalogue

- **WHEN** un administrateur enregistre une modification
- **THEN** CAB valide le libellé et, pour APT, les provenances du paquet et des liens modifiés dans les index actifs
- **AND** pour Github, CAB vérifie une release compatible avec la version majeure, l’artefact et le membre saisis lorsque ces réglages changent
- **AND** pour Flatpak, CAB conserve la référence Flathub du paquet

#### Scenario: Retrouver la modification après rechargement

- **WHEN** l’enregistrement a réussi
- **THEN** la fiche se ferme et le tableau reflète les métadonnées persistées
- **AND** CAB conserve les reçus et l’état local sans lancer d’installation, de mise à jour ni de désinstallation

#### Scenario: Refuser une écriture impossible

- **WHEN** les données sont invalides, une opération est protégée ou la révision des métadonnées a changé
- **THEN** CAB refuse la modification et la fiche conserve le brouillon avec le diagnostic

#### Scenario: Réserver l’édition aux administrateurs

- **WHEN** un utilisateur authentifié sans droit d’administration consulte le catalogue ou appelle la route d’édition
- **THEN** Éditer est absent et l’API refuse l’écriture
