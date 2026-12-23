## ADDED Requirements

### Requirement: Actualisation groupée des catalogues de paquets DevOps

CAB MUST permettre à un administrateur d’actualiser l’ensemble du catalogue de paquets gérés du moteur choisi. CAB MUST actualiser les index APT avant tout relevé APT explicitement demandé, pour un paquet ou le catalogue.

#### Scenario: Actualiser l’ensemble d’un catalogue filtré

- **WHEN** un administrateur sélectionne Actualiser dans le titre du catalogue
- **THEN** CAB actualise tous les paquets gérés par ce moteur indépendamment de la recherche et de la pagination, puis expose le résultat

#### Scenario: Échec de l’actualisation des index APT

- **WHEN** APT ne valide pas l’actualisation de ses index
- **THEN** CAB indique l’échec et conserve le dernier relevé réussi sans procéder à une installation

### Requirement: Échéances automatiques des catalogues de paquets DevOps

CAB MUST persister une échéance indépendante pour chaque moteur. À chaque cycle, CAB MUST tirer un nouveau délai aléatoire de 24 heures au plus, distinct du délai précédent. CAB MUST reprendre une échéance dépassée dès que le moteur peut effectuer le relevé.

#### Scenario: Reprendre une échéance après redémarrage

- **WHEN** CAB redémarre avec une échéance dépassée
- **THEN** il demande l’actualisation correspondante sans installer de paquet et affiche le dernier résultat connu jusqu’au nouveau relevé

### Requirement: Confirmation des mises à jour groupées par moteur

CAB MUST limiter les mises à jour groupées aux paquets installés et gérés dont une mise à jour est disponible. L’Overview MUST afficher l’identité, la version installée et la version cible de chaque paquet, ainsi que les changements de dépendances prévus par APT. CAB MUST vérifier l’autorité, les préconditions et la validité du plan avant toute mutation.

#### Scenario: Consulter la liste des mises à jour et confirmer

- **WHEN** un administrateur active Mettre à jour dans le catalogue ou choisit ce moteur depuis le bandeau
- **THEN** CAB ouvre l’Overview du moteur et soumet le lot après confirmation explicite, avec un résultat consultable pour chacun des paquets

#### Scenario: Aucun paquet ne peut être mis à jour

- **WHEN** le catalogue ne contient aucune mise à jour disponible
- **THEN** le bouton Mettre à jour reste visible et désactivé et n’ouvre aucun parcours

#### Scenario: Plan changé ou reçu incertain

- **WHEN** le plan confirmé n’est plus actuel ou un effet antérieur reste indéterminé
- **THEN** CAB conserve les reçus, affiche le diagnostic et ne rejoue pas la mutation protégée

## MODIFIED Requirements

### Requirement: Étiquette de mise à jour dans le bandeau

CAB MUST afficher près de sa version une étiquette Mise à jour si une version stable officielle plus récente de CAB est confirmée, si son job reste à suivre ou si un paquet géré dispose d’une mise à jour. Le clic MUST ouvrir un Overview. Une demande CAB en cours MUST NOT être réémise après navigation ou indisponibilité temporaire.

#### Scenario: Clic sur l’étiquette

- **WHEN** un utilisateur authentifié clique Mise à jour
- **THEN** CAB ouvre l’Overview sans lancer de mutation
- **AND** il affiche au plus quatre entrées disponibles avec leurs logos, dans l’ordre CAB, APT, Github et Flatpak, ainsi que l’état du job CAB et sa version vérifiée lorsqu’ils sont disponibles

#### Scenario: Choisir une mise à jour dans le bandeau

- **WHEN** un administrateur choisit un moteur dans l’Overview
- **THEN** CAB ouvre sa confirmation groupée
- **AND** l’entrée CAB conduit au job système commun au MCP, sans sudo ni LLM intermédiaire, avec succès annoncé après activation vérifiée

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
