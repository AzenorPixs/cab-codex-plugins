## MODIFIED Requirements

### Requirement: Espace DevOps
L’espace DevOps MUST reprendre la disposition de Projets, avec une colonne gauche sans bouton d’ajout et un menu horizontal. Sa colonne gauche MUST proposer Base de Données, Docker, Frameworks, Langages, Projets, Système et Tests, dans cet ordre et avec un lien par rubrique. Le menu horizontal MUST commencer par une icône Maison accessible qui ouvre /devops. Sur /devops, la Maison MUST être l’unique entrée horizontale.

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
- **THEN** le menu horizontal propose Maison puis Paquet, qui ouvre `/devops/system/packages`

#### Scenario: Naviguer dans les paquets
- **WHEN** l’utilisateur ouvre Paquet ou accède directement à un inventaire de paquets
- **THEN** les liens APT, Github et Flatpak s’affichent dans cet ordre et pointent vers `/devops/system/packages/apt`, `/devops/system/packages/github` et `/devops/flatpak/packages/flatpak`
- **AND** la rubrique Système et le lien de la source courante indiquent la sélection

#### Scenario: Accéder directement à Flatpak
- **WHEN** l’utilisateur ouvre `/devops/flatpak`
- **THEN** le portail ouvre `/devops/flatpak/packages/flatpak` avec la même navigation que dans Paquet

#### Scenario: Ouvrir les réglages des projets

- **WHEN** un utilisateur active Projets dans le menu DevOps ou ouvre directement `/devops/projects`
- **THEN** la rubrique Projets indique la sélection et le menu horizontal conserve la Maison vers `/devops`
- **AND** les administrateurs accèdent aux réglages POSIX, à leur réactualisation et à la licence par défaut avec les contrôles d’accès existants
- **AND** la page MUST NOT afficher les sections « Associations Web–Codex » et « Projets à résoudre »

#### Scenario: Suivre un ancien lien vers les réglages des projets

- **WHEN** un utilisateur ouvre `/administration/projects`
- **THEN** le portail redirige vers `/devops/projects`

### Requirement: Réglages POSIX des projets en JSON

Les chemins et identités POSIX des projets MUST provenir de `/etc/cab/cab.json`. Les chemins MUST être absolus et les identités MUST exister. Pour créer un projet, la racine des projets MUST exister et être utilisable par le compte POSIX.

#### Scenario: Champs et valeurs par défaut

- **WHEN** un administrateur ouvre DevOps → Projets
- **THEN** CAB MUST afficher à gauche les chemins des outils et des projets, les droits des dossiers puis ceux des fichiers non exécutables, et à droite le compte, le groupe, les droits des fichiers exécutables puis les extensions.
- **AND** les colonnes MUST s’empiler lorsque la zone de contenu est étroite.
- **AND** les valeurs de repli des chemins et des identités restent `/root`, `/root/projects`, `root` et `root`.
- **AND** les valeurs par défaut des quatre nouveaux réglages MUST être `2770`, `0770`, `0660` et `.sh,.bash`.

#### Scenario: Projection et changement local du fichier

- **WHEN** CAB démarre ou détecte une modification valide du fichier
- **THEN** CAB MUST projeter les valeurs effectives dans la table PostgreSQL `administration` et les diffuser via Electric sans rechargement.

#### Scenario: Réglage enregistré

- **WHEN** un administrateur enregistre des réglages valides à partir d’une révision courante
- **THEN** CAB MUST sauvegarder le JSON et diffuser la projection mise à jour aux autres administrateurs.
- **AND** les modes MUST être quatre chiffres octaux. Le mode des fichiers exécutables MUST autoriser l’exécution et celui des autres fichiers MUST retirer l’exécution. Les modes de fichiers avec des bits spéciaux MUST être refusés.
- **AND** la liste d’extensions MUST accepter les suffixes précédés d’un point et séparés par des virgules. Une liste vide MUST être acceptée.

#### Scenario: Fichier invalide ou projection temporairement indisponible

- **WHEN** une lecture du JSON échoue ou la projection PostgreSQL est indisponible
- **THEN** la dernière projection valide MUST être conservée et la synchronisation MUST reprendre lors d’une lecture valide et disponible.

#### Scenario: Accès au flux de réglages

- **WHEN** un utilisateur anonyme ou non administrateur demande le flux Electric des réglages
- **THEN** CAB MUST refuser la demande.

### Requirement: Administration par sections et menus latéraux

Projets MUST disposer d’un menu latéral au bord gauche, sans marge extérieure. L’administration MUST proposer ses sections sous les routes /administration/agents, /administration/database, /administration/binaries, /administration/git, /administration/interface, /administration/update et /administration/web-server. /administration/database MUST permettre d’accéder aux paramètres de base de données.

#### Scenario: Navigation entre paramètres
- **WHEN** l’administrateur sélectionne une section dans la barre gauche
- **THEN** la route anglaise correspondante affiche ses seuls paramètres et le menu reste visible
- **AND** le menu Administration MUST NOT proposer la rubrique Projets

### Requirement: Apparence de l’administration CAB

Administration MUST conserver le lien du bandeau commun et le menu latéral
au bord gauche, sans marge extérieure. Le menu MUST porter le titre
Administration et présenter Agents, Base de données, Binaires, Git,
Interface, Mise à jour et Serveur Web dans l’ordre déclaré. La
section courante MUST être identifiable. Les sous-pages MUST NOT afficher
la mention du chemin de configuration `/etc/cab/cab.json`.

#### Scenario: Consulter l’accueil Administration

- **WHEN** un utilisateur ouvre `/administration`
- **THEN** le menu latéral reste visible avec son titre Administration
- **AND** le corps de la page MUST NOT afficher le titre principal « Administration »
- **AND** le bloc Binaires porte un titre cliquable et affiche Actifs à gauche et Inactifs à droite avec des couleurs distinctes
- **AND** les liens des compteurs ouvrent leurs onglets respectifs

#### Scenario: Consulter les listes de binaires

- **WHEN** un administrateur ouvre Binaires
- **THEN** les onglets Actifs et Inactifs ont une présentation commune et la navigation de tableau suit les réglages administratifs partagés
- **AND** l’échelle de police s’applique après la taille de référence aux en-têtes, aux valeurs et aux chemins
- **AND** la taille par défaut avant mise à l’échelle est de 20 px pour les en-têtes et les valeurs, et de 19 px pour les chemins d’exécutables
- **AND** la hauteur des lignes et l’interligne restent réglés séparément de la taille des caractères

#### Scenario: Consulter les réglages des agents et de l’interface

- **WHEN** un administrateur ouvre Agents ou Interface dans Administration
- **THEN** les réglages Agents présentent les états et informations MCP avec les agents concernés, ainsi que les rappels et la complétion dans des blocs adaptés à la largeur
- **AND** Interface présente les réglages généraux et les profils de résolution, avec leurs valeurs effectives et les commandes de personnalisation

#### Scenario: Consulter les autres sections

- **WHEN** un administrateur choisit Mise à jour, Git, Base de données ou Serveur Web
- **THEN** Mise à jour présente les versions locale et distante et la commande manuelle
- **AND** Git présente ses réglages et états propres à la section
- **AND** Base de données présente ses paramètres avec les champs sensibles masqués
- **AND** Serveur Web présente les paramètres d’écoute dans Réseau et l’indication de redémarrage quand elle est requise

### Requirement: Licence par défaut administrée des projets

CAB MUST conserver une préférence globale de licence dans PostgreSQL et initialiser les installations à WTFPL. La préférence MUST être indépendante de la projection des réglages POSIX. La lecture et l’écriture MUST être réservées aux administrateurs.

#### Scenario: Consulter la préférence

- **WHEN** un administrateur ouvre DevOps → Projets
- **THEN** le menu « Licence par défaut » figure à gauche et présente toutes les lignes de `licence` par nom, y compris les licences sans catégorie
- **AND** le menu indique la valeur enregistrée ou signale qu’elle est devenue indisponible

#### Scenario: Modifier la préférence

- **WHEN** un administrateur enregistre une licence présente au catalogue
- **THEN** CAB conserve le choix en PostgreSQL après rechargement et redémarrage
- **AND** la synchronisation des réglages POSIX préserve ce choix

#### Scenario: Refuser une écriture invalide

- **WHEN** une demande propose une licence inconnue ou provient d’une session dépourvue du droit administrateur
- **THEN** CAB refuse la demande et conserve la dernière préférence enregistrée

### Requirement: Génération du modèle DEVOPS.md

CAB MUST générer le modèle DEVOPS.md version 0.9 dans son dossier de modèles d’exécution, au démarrage si nécessaire et au moins une fois par jour de service avec échéance aléatoire et rattrapage. La fiche MUST proposer « Régénérer » aux administrateurs à côté d’« Ouvrir DEVOPS.md ». Le portail MUST servir le dernier document produit avec succès.

#### Scenario: Inventorier l’environnement

- **WHEN** la génération démarre automatiquement ou sur demande d’un administrateur
- **THEN** CAB collecte la provenance, le système, le matériel, les logiciels, les langages, les dépendances, les références de prompts et les navigateurs selon les méthodes DIU adaptées au contexte CAB
- **AND** CAB utilise les chemins et les identités POSIX d’DevOps → Projets, signale les observations indisponibles et garde les sondes bornées, sans installation ni divulgation de secrets

#### Scenario: Converger après une génération

- **WHEN** le document est généré avec succès
- **THEN** CAB publie son contenu complet et recalcule le SHA-256 à partir des octets servis
- **AND** la version, la révision, les compteurs et l’horodatage sont persistés et diffusés au tableau via Electric

#### Scenario: Confirmer et actualiser après une régénération manuelle

- **WHEN** la régénération manuelle réussit et le tableau est ouvert dans un autre onglet
- **THEN** la fiche affiche une confirmation accessible
- **AND** le tableau affiche le SHA-256 du nouveau document sans rechargement, y compris si son onglet est en arrière-plan

#### Scenario: Génération interrompue ou refusée

- **WHEN** la collecte ou l’écriture échoue, ou la commande est demandée sans les droits requis
- **THEN** CAB signale l’échec ou refuse la commande et conserve le dernier document valide
- **AND** une réconciliation reprend la projection en cas d’interruption après écriture

#### Scenario: Détecter la plateforme et rendre le relevé générique
- **WHEN** CAB démarre
- **THEN** CAB MUST détecter et conserver le contexte hôte et distinguer un résultat none d’un résultat indisponible
- **AND** le modèle MUST afficher les règles de lecture de project.env, le périmètre du relevé et les sections Matériels, Logiciels, Langages, Outils de spécification et Prompts selon la hiérarchie validée

#### Scenario: Sonder le TPM dans les trois environnements
- **WHEN** le modèle est généré
- **THEN** CAB MUST distinguer le résultat TPM de l’hôte, d’un conteneur Docker local et du conteneur LXC configuré
- **AND** les sondes MUST être bornées et restituer leurs ressources
- **AND** la rubrique Docker MUST être présente quand Docker est détecté sur l’hôte, et la rubrique LXC quand son accès est configuré dans Administration → DevOps

## REMOVED Requirements

### Requirement: Association vérifiée des comptes Web et des profils Codex

**Raison**

La consultation des projets READY depuis leur racine native vérifiée repose sur le profil Codex actif et authentifié. La gestion Web des anciennes attributions de consultation est retirée.

**Migration**

Les associations, les preuves du créateur et l’historique des révocations restent conservés. Les contrôles des opérations à effet restent applicables.
