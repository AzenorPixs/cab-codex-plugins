## MODIFIED Requirements

### Requirement: Présentation cohérente des pages Paquets DevOps

Les titres de Système, Paquets, APT, Github et Flatpak MUST suivre la typographie et l'espace sous le menu de la page Incidents. Le tableau APT MUST employer le modèle d'onglets de tableau CAB.

#### Scenario: Consulter la synthèse Paquets

- **WHEN** l'utilisateur ouvre Paquets
- **THEN** les titres APT, Github et Flatpak ouvrent la page de leur moteur
- **AND** chaque bloc affiche Source et Catalogue CAB, ainsi que le nombre d'entrées du catalogue détectées comme installées
- **AND** le titre du bloc porte le lien vers la page du moteur

#### Scenario: Consulter la colonne État

- **WHEN** l'utilisateur consulte le tableau APT, Github ou Flatpak
- **THEN** les états se présentent par un pictogramme avec un libellé accessible et une infobulle
- **AND** un paquet installé à mettre à jour affiche les pictogrammes Installé et Mise à jour disponible sur une ligne au fond distinct
- **AND** le libellé Mise à jour disponible reste accessible. Visuellement, il apparaît dans l’infobulle native au survol du pictogramme et n’occupe aucune place dans la cellule au repos.

#### Scenario: Consulter les clés d'un dépôt APT

- **WHEN** l'utilisateur consulte la colonne Clé GPG
- **THEN** la cellule affiche deux lignes au maximum
- **AND** quand plusieurs clés dépassent ce résumé, la cellule ouvre la fiche qui liste toutes les empreintes et leurs dates de validité

#### Scenario: Sélectionner un onglet APT au clavier

- **WHEN** l'utilisateur sélectionne Paquets ou Dépôts au clavier
- **THEN** la sélection et le panneau actif se comportent comme les onglets du tableau Incidents

#### Scenario: Consulter les actions du catalogue

- **WHEN** un administrateur ouvre un des trois catalogues
- **THEN** les boutons Actualiser et Mettre à jour s’affichent à droite du titre du catalogue

