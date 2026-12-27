## ADDED Requirements

### Requirement: Suites et états dans les tableaux de paquets

Le tableau des dépôts APT MUST afficher Suite après URL du dépôt et État avant Horodatage. La première colonne MUST afficher le nom du dépôt sur sa seule ligne de contenu. En largeur réduite, la colonne URL du dépôt MUST absorber la réduction en priorité et tronquer une URL débordante par une ellipse sur une ligne, avec accès à l’adresse complète.

#### Scenario: Consulter la suite d’un dépôt APT

- **WHEN** la suite contient une barre oblique
- **THEN** la cellule Suite présente la partie située après la dernière barre oblique
- **AND** la cellule affiche un tiret si cette partie est vide
- **AND** une suite sans barre oblique est présentée telle quelle

#### Scenario: Lire entièrement la clé GPG dans le tableau

- **WHEN** la colonne Clé GPG affiche une empreinte et une date de validité
- **THEN** les deux valeurs s’affichent entièrement, sans ellipse
- **AND** la fiche de détail reste accessible lorsque le dépôt possède plusieurs clés

#### Scenario: Consulter la présence d’un dépôt ou d’un paquet

- **WHEN** un utilisateur consulte l’état de présence d’un dépôt APT ou d’un paquet dans les catalogues APT, Github ou Flatpak
- **THEN** une coche verte signale un dépôt actif ou un paquet installé
- **AND** un tiret blanc, lisible sur son fond, signale un dépôt ou paquet absent
- **AND** les pictogrammes fournissent chacun un libellé accessible et une infobulle
- **AND** les états distincts des paquets et l’indicateur de mise à jour restent accessibles
