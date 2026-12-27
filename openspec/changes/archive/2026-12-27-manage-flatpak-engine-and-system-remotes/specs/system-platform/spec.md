## ADDED Requirements

### Requirement: Cycle de vie du moteur Flatpak système

CAB MUST afficher à droite du titre du bloc Flatpak un interrupteur 0/1 qui reflète l’état réellement observé sur l’hôte. Seul un administrateur MUST pouvoir confirmer un changement dans un Overview présentant les effets APT et Flatpak. CAB MUST distinguer l’absence, la configuration incomplète et l’observation indisponible. CAB MUST limiter les catalogues à la consultation si le moteur est indisponible, y compris via API, et conserver les derniers relevés.

#### Scenario: Activer le moteur Flatpak

- **WHEN** un administrateur confirme le plan d’activation actuel
- **THEN** CAB installe au besoin le paquet APT flatpak avec ses recommandations et les intégrations disponibles des bureaux détectés
- **AND** le catalogue APT rattache bubblewrap, fuse3 et xdg-dbus-proxy à flatpak
- **AND** CAB assure le dépôt officiel Flathub système actif et affiche 1 après vérification

#### Scenario: Désinstaller le paquet moteur

- **WHEN** un administrateur confirme le plan de désactivation actuel
- **THEN** CAB désinstalle le paquet flatpak et les intégrations dépendantes prévues dans le plan
- **AND** les applications Flatpak, leurs données et dépôts sont conservés
- **AND** CAB n’affiche 0 qu’en accord avec l’état observé

#### Scenario: Changement concurrent ou partiel

- **WHEN** le plan a changé ou un prérequis manque après exécution
- **THEN** CAB expose l’état réel et le reçu, bloque les actions indisponibles et demande une nouvelle confirmation si le plan change

### Requirement: Dépôts Flatpak système

CAB MUST présenter les onglets Paquet et Dépôts sur la page du catalogue Flatpak. Dépôts MUST présenter les remotes système et leur état, dont Flathub officiel par défaut. Un administrateur MUST pouvoir ajouter un dépôt supplémentaire après un Overview présentant sa provenance et sa vérification de signature. CAB MUST préserver un dépôt utilisé par une application installée.

#### Scenario: Ajouter une origine supplémentaire

- **WHEN** un administrateur confirme l’ajout d’un dépôt système vérifié
- **THEN** CAB ajoute le dépôt et permet de l’utiliser comme origine d’une application du catalogue

## MODIFIED Requirements

### Requirement: Inscription au catalogue des applications Flatpak

La page Flatpak MUST présenter dans l’onglet Paquet un formulaire administrateur avec le nom, l’identifiant exact et l’origine système sélectionnée. Flathub MUST être présélectionné. CAB MUST vérifier la référence stable compatible sur ce dépôt et conserver son origine. Les entrées historiques MUST continuer à utiliser Flathub.

#### Scenario: Consulter la page Flatpak

- **WHEN** un administrateur ouvre le catalogue Flatpak alors que le moteur est disponible
- **THEN** le formulaire d’ajout apparaît sous le tableau de l’onglet Paquet

#### Scenario: Ajouter une application de la branche stable

- **WHEN** l’administrateur valide le nom et un identifiant vérifiable sur un dépôt système actif
- **THEN** CAB enregistre l’application et son origine dans le catalogue
- **AND** l’installation reste une action confirmée distincte

#### Scenario: Refuser un doublon ou une référence indisponible

- **WHEN** l’identifiant est invalide, déjà inscrit ou introuvable sur le dépôt sélectionné ou que la source est indisponible
- **THEN** CAB indique le résultat et conserve le catalogue existant

### Requirement: Catalogue autonome des applications Flatpak

CAB MUST conserver un catalogue Flatpak en PostgreSQL et permettre sa consultation authentifiée sur la page Flatpak existante. Le catalogue MUST préconfigurer NotepadNext et Postman depuis le remote système Flathub sur la branche stable. L'inventaire système reste consultable.

#### Scenario: Consulter les applications gérées

- **WHEN** l'utilisateur ouvre la page Flatpak
- **THEN** CAB affiche application, identifiant, versions locale et du dépôt configuré, état, horodatage et actions, avec recherche, pagination et fiche de détail
- **AND** CAB distingue absence, indisponibilité et dernière observation conservée

#### Scenario: Identifier une mise à jour

- **WHEN** une révision du dépôt configuré diffère de la révision installée de la référence gérée
- **THEN** CAB présente la mise à jour même si le libellé de version est identique

### Requirement: Présentation cohérente des pages Paquets DevOps

Les titres de Système, Paquets, APT, Github et Flatpak MUST suivre la typographie et l'espace sous le menu de la page Incidents. Les tableaux APT et Flatpak MUST employer le modèle d’onglets de tableau CAB.

Les barres d’onglets des catalogues APT et Flatpak MUST commencer à la même distance verticale du bord inférieur du titre que le tableau du catalogue Github à largeur de fenêtre et réglages d’interface identiques.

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

- **WHEN** l’utilisateur sélectionne un onglet du catalogue APT ou Flatpak au clavier
- **THEN** la sélection et le panneau actif se comportent comme les onglets du tableau Incidents

#### Scenario: Consulter les actions du catalogue

- **WHEN** un administrateur ouvre un catalogue dont le moteur est disponible
- **THEN** les boutons Actualiser et Mettre à jour s’affichent à droite du titre du catalogue

#### Scenario: Consulter les trois catalogues de paquets

- **WHEN** l’utilisateur ouvre les catalogues APT, Github et Flatpak avec la même largeur de fenêtre et les mêmes réglages d’interface
- **THEN** l’espace des titres APT et Flatpak à leur barre d’onglets correspond à l’espace du titre au bord du tableau Github
- **AND** les onglets des catalogues APT et Flatpak restent sélectionnables au clavier

### Requirement: Édition des métadonnées des catalogues de paquets DevOps

CAB MUST permettre à un administrateur d’éditer les métadonnées d’une entrée APT, Github ou Flatpak depuis l’action Éditer du tableau lorsque le moteur est disponible. L’identifiant du paquet reste stable. Les écritures MUST vérifier les droits et la révision des métadonnées.

#### Scenario: Ouvrir la fiche du paquet

- **WHEN** un administrateur active Éditer
- **THEN** la fiche du paquet affiche ses métadonnées courantes et son identifiant en lecture seule
- **AND** l’administrateur peut annuler sans écrire

#### Scenario: Valider les champs propres au catalogue

- **WHEN** un administrateur enregistre une modification
- **THEN** CAB valide le libellé et, pour APT, les provenances du paquet et des liens modifiés dans les index actifs
- **AND** pour Github, CAB vérifie une release compatible avec la version majeure, l’artefact et le membre saisis lorsque ces réglages changent
- **AND** pour Flatpak, CAB conserve la référence et le dépôt système du paquet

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

### Requirement: Commandes des moteurs sur l’accueil Paquets

Chaque bloc de la page Paquets MUST présenter à droite de son titre deux icônes accessibles aux administrateurs pour actualiser et mettre à jour le catalogue du moteur lorsqu’il est disponible.

#### Scenario: Actualiser les paquets gérés depuis un bloc

- **WHEN** un administrateur choisit Actualiser dans le bloc APT, GitHub ou Flatpak
- **THEN** CAB MUST déclencher l’actualisation groupée du catalogue de ce seul moteur et présenter les mêmes états que sur la page du catalogue

#### Scenario: Ouvrir la mise à jour groupée depuis un bloc

- **WHEN** un administrateur choisit Mise à jour dans le bloc d’un moteur qui a des paquets installés, gérés et éligibles
- **THEN** CAB MUST ouvrir le même Overview de confirmation et de résultat que la page de ce moteur

#### Scenario: Présenter les actions selon les droits et la disponibilité

- **WHEN** aucun paquet installé et géré par CAB n’est éligible sur un moteur disponible
- **THEN** l’icône Mise à jour MUST rester visible et désactivée pour un administrateur

#### Scenario: Consulter les blocs sans droit d’administration

- **WHEN** un utilisateur authentifié sans droit d’administration consulte les blocs
- **THEN** les deux icônes MUST être absentes
