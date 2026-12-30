## MODIFIED Requirements

### Requirement: Métadonnées des instances PostgreSQL dans DevOps

Le titre Instances MUST reprendre l’espace sous le menu horizontal des pages Projets. Les blocs non installés MUST reprendre le rendu noir et blanc des blocs Forges. CAB MUST stocker en base les réglages et les observations par cluster. Le menu de cette rubrique et de ses fiches MUST proposer Maison vers /devops/database et un lien par cluster en ligne. Les liens MUST ouvrir les fiches par nom et distinguer les homonymes par leur majeure.

#### Scenario: Sélectionner une catégorie d’instances

- **WHEN** l’utilisateur ouvre ou recharge /devops/database
- **THEN** CAB MUST afficher sous le titre Instances les onglets Docker, MariaDB et PostgreSQL dans cet ordre, avec PostgreSQL sélectionné
- **AND** le panneau PostgreSQL MUST présenter le catalogue et les blocs existants, avec leurs liens et leurs actions
- **WHEN** l’utilisateur sélectionne Docker ou MariaDB à la souris ou au clavier
- **THEN** CAB MUST afficher « Inventaire non disponible » dans le panneau correspondant

#### Scenario: Consulter une instance

- **WHEN** l’utilisateur active un nom de cluster depuis un bloc ou le menu
- **THEN** CAB ouvre la fiche du cluster par une route dédiée, dont /devops/database/cab pour le cluster cab sur l’hôte
- **AND** CAB résout chaque cluster séparément. La route /devops/database/postgresql-17 MUST NOT ouvrir une fiche de cluster

#### Scenario: Installer avec des ports occupés

- **WHEN** l’administrateur installe une instance PostgreSQL
- **THEN** CAB utilise 127.0.0.1 et le premier port disponible sur l’hôte à partir de 5432, par incréments de un

#### Scenario: Éditer l’adresse et le port

- **WHEN** l’administrateur active Éditer sur un bloc modifiable et confirme des réglages
- **THEN** CAB valide les valeurs, revérifie la disponibilité avant bascule et refuse un port occupé, y compris par Docker
- **AND** CAB vérifie le serveur et le port effectifs avant de confirmer l’application et rétablit les réglages précédents si le redémarrage échoue
#### Scenario: Afficher la commande Éditer sur les blocs d’instances

- **WHEN** un utilisateur consulte les blocs d’instances
- **THEN** chaque bloc MUST afficher le bouton Éditer. Le bouton MUST être grisé pour un bloc sans instance disponible

#### Scenario: Présenter le cluster utilisé par CAB dans la liste

- **WHEN** un utilisateur active Éditer sur le bloc du cluster utilisé par CAB
- **THEN** CAB MUST ouvrir l’Overview avec les réglages disponibles en lecture seule et Enregistrer grisé
- **AND** l’Overview MUST NOT émettre de demande de modification. Le bloc MUST NOT afficher de libellé de protection

#### Scenario: Consulter le cluster utilisé par CAB

- **WHEN** un utilisateur ouvre la fiche du cluster utilisé par CAB
- **THEN** CAB indique que l’instance est protégée et permet de consulter ses bases
- **AND** l’API MUST refuser toute mutation de ses réglages d’écoute et toute modification d’un rôle existant avant tout effet sur ce cluster. Les actions sur ses bases ordinaires suivent les scénarios d’édition et de suppression. La création d’une base et de son nouveau rôle dédié suit le scénario de création

### Requirement: Bases et utilisateurs d’une instance PostgreSQL

La fiche du cluster MUST avoir pour titre Base de données et afficher une ligne par base dans le tableau Nom, Utilisateur(s), Chemin, Taille, Devops et Actions. Chemin MUST indiquer les chemins propres à la base dans ses tablespaces. Taille MUST indiquer sa taille mesurée. Sur le cluster utilisé par CAB, les identifiants des rôles MUST être présentés en lecture seule.

#### Scenario: Consulter deux bases du même cluster

- **WHEN** le cluster héberge plusieurs bases ou une base utilise un tablespace distinct
- **THEN** chaque ligne affiche ses propres chemins et sa propre taille

#### Scenario: Identifier les utilisateurs qui ont des droits sur la base

- **WHEN** un utilisateur consulte le tableau des bases
- **THEN** la colonne Utilisateur(s) MUST afficher le propriétaire s’il peut se connecter et les rôles de connexion qui détiennent CONNECT, CREATE ou TEMPORARY directement ou par héritage sur cette base
- **AND** un droit dû uniquement à PUBLIC ou au statut de superutilisateur MUST NOT suffire à afficher le rôle
- **AND** la liste MUST être actualisée après un transfert de propriété, un octroi ou une révocation

#### Scenario: Gérer les droits d’une base

- **WHEN** un administrateur ouvre Éditer sur une ligne, y compris pour un modèle ou une base du cluster utilisé par CAB
- **THEN** l’Overview affiche les droits directs et hérités et permet l’octroi ou la révocation des droits modifiables sur cette base
- **AND** la révocation préserve le rôle PostgreSQL et ses droits sur les autres bases
- **AND** l’Overview MUST permettre de choisir un rôle de connexion qui n’a encore aucun droit spécifique
- **AND** l’API MUST refuser une révocation qui retirerait un droit nécessaire au compte applicatif de CAB, y compris un droit hérité

#### Scenario: Changer le propriétaire d’une base ordinaire

- **WHEN** un administrateur ouvre Éditer pour une base ordinaire, y compris sur le cluster utilisé par CAB
- **THEN** l’Overview affiche le propriétaire actuel et permet de lui substituer un rôle de connexion existant sur cette instance
- **AND** CAB vérifie l’OID, le nom et le propriétaire attendu avant le transfert, vérifie le nouveau propriétaire et actualise l’Overview et le tableau
- **AND** CAB refuse le transfert pour la base applicative CAB, la base postgres, les bases modèles, un rôle inconnu ou une fiche périmée

#### Scenario: Autoriser une base pour les tests DevOps

- **WHEN** un administrateur ouvre Éditer sur une base ordinaire, y compris sur le cluster utilisé par CAB
- **THEN** l’Overview permet d’activer ou de désactiver le drapeau Devops de cette base
- **AND** le tableau affiche une coche verte avec un libellé accessible lorsque le drapeau est actif et un tiret blanc dans le cas contraire
- **AND** une base sans drapeau enregistré est considérée comme inactive
- **AND** CAB refuse la modification du drapeau pour la base applicative CAB, la base postgres et les bases modèles

#### Scenario: Éditer un utilisateur

- **WHEN** un administrateur active un utilisateur dans la colonne Utilisateur(s) ou dans l’Overview d’édition d’un cluster modifiable
- **THEN** CAB affiche son identifiant et permet de modifier l’identifiant ou de remplacer le mot de passe du rôle
- **AND** le renommage conserve les droits, le champ du nouveau mot de passe est vide et masqué et l’Overview indique la portée sur l’instance
- **AND** CAB exclut le mot de passe des réponses, de sa projection et de ses traces

#### Scenario: Protéger manuellement une base ordinaire

- **WHEN** un administrateur crée ou édite une base ordinaire sur une instance
- **THEN** CAB permet de définir un drapeau Protégé indépendant de DevOps, inactif par défaut
- **AND** CAB vérifie le nom et l’OID avant d’enregistrer le drapeau depuis Éditer
- **AND** le drapeau empêche la suppression par CAB et permet toujours la modification du propriétaire et du drapeau DevOps

#### Scenario: Supprimer une base ordinaire

- **WHEN** un administrateur confirme la suppression d’une base ordinaire sans drapeau Protégé, y compris sur le cluster utilisé par CAB, dans un Overview identifiant la base et son instance
- **THEN** CAB vérifie l’identité de la base avant de la supprimer et actualise le tableau après succès
- **AND** le retrait d’une base marquée DevOps actualise l’inventaire et déclenche la génération du modèle général puis des relevés des projets
- **AND** une annulation ou un refus de PostgreSQL conserve la base

#### Scenario: Protéger les bases de maintenance ou utilisées par CAB

- **WHEN** un administrateur active la corbeille de la base applicative CAB, de la base postgres, d’un modèle ou d’une base marquée Protégé
- **THEN** CAB ouvre un Overview avec le motif de protection et l’impossibilité de supprimer cette base
- **AND** l’API refuse la suppression avant tout effet sur une base protégée, même lors d’un appel direct

#### Scenario: Créer une base et son rôle dédié

- **WHEN** un administrateur ouvre « Ajouter une base de données » sur la fiche d’une instance
- **THEN** CAB affiche un Overview avec le nom obligatoire, l’identifiant du nouveau rôle, l’indication des droits de propriétaire Connexion, Création de schémas et Objets temporaires, le mot de passe initial et les cases Devops et Protégé
- **AND** le mot de passe est masqué par défaut, un bouton permet de le révéler et la génération produit 22 caractères comprenant les quatre familles
- **AND** à la validation, CAB crée la base sous son nom en minuscules, crée le rôle dédié et lui attribue la propriété de la base. Il actualise le tableau après succès
- **AND** CAB protège les bases et les rôles existants, refuse un nom déjà pris et vérifie l’issue de toute création interrompue avant de la déclarer réussie
- **AND** CAB chiffre le secret conservé dans son stockage avec son mécanisme existant, utilise SCRAM sur PostgreSQL et exclut le secret des réponses, des traces et de l’inventaire
- **AND** ce parcours est également autorisé sur le cluster de CAB pour la nouvelle base et son nouveau rôle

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

#### Scenario: Déclencher la régénération sur création d’une base Devops

- **WHEN** une base est créée avec Devops coché ou l’inventaire est modifié par désactivation, activation ou suppression d’une base marquée
- **THEN** CAB régénère automatiquement le DEVOPS.md général avec l’inventaire actualisé, en ajoutant ou retirant la base concernée
- **AND** la publication du modèle général déclenche ensuite la régénération du DEVOPS.md de chaque projet admissible avec la nouvelle référence
- **AND** une base créée sans la case cochée ne déclenche pas cette régénération
