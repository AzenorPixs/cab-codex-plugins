## MODIFIED Requirements

### Requirement: Suites et états dans les tableaux de paquets

Le tableau des dépôts APT MUST afficher Suite après URL et État avant Horodatage. En mode tableau, Nom du dépôt MUST avoir une largeur fixe et Suite MUST se dimensionner selon la valeur la plus large. Les noms et les suites MUST rester lisibles en entier. L’URL MUST se réduire en priorité et afficher une ellipse sur débordement, avec accès à l’adresse complète.

Les dépôts MUST afficher Logo en première colonne, avec la marque reconnue ou un pictogramme de dépôt générique.

#### Scenario: Identifier visuellement les dépôts APT

- **WHEN** l’utilisateur consulte les dépôts APT
- **THEN** la colonne Logo précède Nom du dépôt
- **AND** les variantes d’un même fournisseur utilisent le même logo
- **AND** LemonLDAP, Wazuh et CrowdSec affichent leur visuel officiel
- **AND** un nom sans correspondance affiche un pictogramme de dépôt générique
- **AND** les logos sont servis avec le portail et restent visibles en mode tableau et en mode compact

#### Scenario: Lire le nom d’un dépôt dans le tableau

- **WHEN** la typographie standard est utilisée en mode tableau
- **THEN** Microsoft Packages (.NET, PowerShell) et NVIDIA Container Toolkit tiennent sur une seule ligne

#### Scenario: Lire un nom de dépôt long

- **WHEN** la longueur d’un nom dépasse la largeur de la colonne Nom du dépôt
- **THEN** le nom s’affiche en entier sur plusieurs lignes dans la même cellule
- **AND** l’utilisateur peut ouvrir la fiche du dépôt depuis ce nom

#### Scenario: Consulter la suite d’un dépôt APT

- **WHEN** la suite contient une barre oblique
- **THEN** la cellule Suite présente la partie située après la dernière barre oblique
- **AND** la cellule affiche un tiret si cette partie est vide
- **AND** une suite sans barre oblique est présentée telle quelle
- **AND** chaque valeur de Suite s’affiche sur une seule ligne et la plus large détermine la largeur de sa colonne en mode tableau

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
