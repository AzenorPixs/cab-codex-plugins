## ADDED Requirements

### Requirement: Typographie des titres principaux du portail

Les titres principaux du portail MUST utiliser la typographie commune de Système et de l’accueil d’un projet. La taille par défaut MUST être de 36 px au-dessus de 700 px et de 30 px jusqu’à 700 px inclus, à l’échelle 100 %, et la graisse par défaut MUST être de 800. Les réglages d’apparence définis MUST rester prioritaires.

#### Scenario: Consulter les différentes pages du portail

- **WHEN** un utilisateur consulte des pages du portail à la même largeur et avec les mêmes réglages
- **THEN** leurs titres principaux partagent la famille, la taille et la graisse

#### Scenario: Consulter une page avec un menu horizontal

- **WHEN** un menu horizontal de page précède son titre principal
- **THEN** l’espace est réduit de 6 px par rapport à la présentation précédente avec les réglages par défaut
- **AND** les réglages explicites d’écart du titre restent actifs
- **AND** l’espace sous le titre des catalogues APT, Github et Flatpak reste aligné

### Requirement: En-tête du catalogue Modèles du projet

Le catalogue Modèles d’un projet MUST afficher sous le menu le nom et la version du projet suivis de « Modèles », avec l’en-tête partagé de Fabrique. Le titre du tableau « Modèles du projet » MUST reprendre la typographie du libellé situé sous les onglets de Sessions.

#### Scenario: Ouvrir la liste Modèles d’un projet

- **WHEN** un utilisateur ouvre la liste Modèles d’un projet accessible
- **THEN** la page affiche les métadonnées et le libellé Modèles dans l’en-tête de projet
- **AND** le titre « Modèles du projet » précède le tableau et partage le style du libellé « Sessions non archivées »
