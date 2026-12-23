## MODIFIED Requirements

### Requirement: Présentation cohérente des pages Paquets DevOps

Les titres de Système, Paquets, APT, Github et Flatpak MUST suivre la typographie et l'espace sous le menu de la page Incidents. Le tableau APT MUST employer le modèle d'onglets de tableau CAB.

La barre d’onglets du catalogue APT MUST commencer à la même distance verticale du bord inférieur du titre que les tableaux des catalogues Github et Flatpak à largeur de fenêtre et réglages d’interface identiques.

#### Scenario: Consulter la synthèse Paquets

- **WHEN** l'utilisateur ouvre Paquets
- **THEN** les titres APT, Github et Flatpak ouvrent la page de leur moteur
- **AND** chaque bloc affiche Source et Catalogue CAB, ainsi que le nombre d'entrées du catalogue détectées comme installées
- **AND** le titre du bloc porte le lien vers la page du moteur

#### Scenario: Consulter la colonne État

- **WHEN** l'utilisateur consulte le tableau APT, Github ou Flatpak
- **THEN** les états se présentent par un pictogramme avec un libellé accessible et une infobulle
- **AND** un paquet installé à mettre à jour affiche les pictogrammes Installé et Mise à jour disponible sur une ligne au fond distinct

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

#### Scenario: Consulter les trois catalogues de paquets

- **WHEN** l’utilisateur ouvre les catalogues APT, Github et Flatpak avec la même largeur de fenêtre et les mêmes réglages d’interface
- **THEN** l’espace du titre APT à la barre d’onglets correspond à l’espace du titre au bord du tableau dans Github et Flatpak
- **AND** les onglets APT Paquets et Dépôts restent sélectionnables au clavier
