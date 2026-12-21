# action-catalog Specification

## Purpose

Le catalogue Actions réunit les prompts et mandats de CAB. Il permet au développeur de consulter, réviser et exporter leur Markdown, puis de composer le cadrage d’un RUN à partir des révisions retenues.

## Requirements

### Requirement: Référentiels Markdown distribués

CAB MUST installer les répertoires prompts et mandats avec leur INDEX.md et leurs fichiers Markdown dans /usr/share/cab. CAB MUST conserver les copies actives sous son répertoire d’état.

#### Scenario: Mise à jour Debian

- **WHEN** le paquet remplace le corpus livré
- **THEN** les éditions des copies actives restent disponibles

### Requirement: Projection et édition des fichiers actifs

CAB MUST projeter chaque fichier Markdown actif et son SHA-256 en PostgreSQL. Le catalogue actions MUST distinguer les types prompt et mandat. Une édition depuis CAB MUST publier le fichier avant de rafraîchir sa projection.

#### Scenario: Conflit avec un éditeur local

- **WHEN** le Markdown sur disque a changé depuis l’ouverture dans CAB
- **THEN** CAB utilise le fichier actuel et signale le conflit à l’éditeur

### Requirement: Navigation et composition du catalogue Actions

Un lancement depuis Actions MUST sélectionner un ou plusieurs prompts et peut sélectionner des mandats autorisés.

#### Scenario: Conservation des révisions

- **WHEN** le RUN est cadré avec les actions sélectionnées
- **THEN** CAB conserve les contenus et empreintes effectivement retenus

#### Scenario: Consulter une fiche

- **WHEN** le développeur clique sur le code d’un prompt ou d’un mandat
- **THEN** CAB ouvre sa fiche à une URL anglaise sous /actions/prompts ou /actions/mandates

#### Scenario: Créer une action

- **WHEN** le développeur ouvre le bouton +
- **THEN** CAB ouvre /actions/add et propose la création d’un prompt ou d’un mandat
- **AND** la création réussie ouvre la fiche de l’action

### Requirement: Exporter les corpus et les révisions

CAB MUST permettre de choisir la destination de chaque famille, de prévisualiser l’export d’une sélection ou d’un référentiel complet, puis d’appliquer les écritures confirmées. CAB MUST préserver les chemins relatifs et signaler les collisions avec les modifications de la destination. CAB MUST lier la confirmation à la famille et à la destination prévisualisées.

#### Scenario: Retour vers le référentiel source

- **WHEN** le développeur choisit le dossier source de la famille et applique le diff prévisualisé
- **THEN** CAB écrit les révisions Markdown autorisées dans ce dossier

### Requirement: Version Markdown projetée et diffusée

CAB MUST stocker la version du Markdown actif dans PostgreSQL pour chaque action. CAB MUST diffuser les modifications de version par Electric et préserver le Markdown actif comme source de vérité.

#### Scenario: Modification de la version d’un document actif

- **WHEN** CAB projette une nouvelle version déclarée par le fichier Markdown
- **THEN** PostgreSQL enregistre la version et Electric l’actualise dans le tableau ouvert

### Requirement: Versions à trois composantes

Le référentiel distribué et les documents déjà présents dans CAB MUST être initialisés à la version 0.0.1. Les versions suivantes MUST suivre le format numérique x.y.z. Le Markdown actif reste la source de vérité.

#### Scenario: Initialisation sur une installation existante

- **WHEN** la version du catalogue est réinitialisée
- **THEN** CAB met à jour la déclaration de version des fichiers existants sans remplacer leur autre contenu

### Requirement: Actions actives, inactives et supprimées

CAB MUST conserver le statut de chaque action en base et le diffuser via Electric. Le lancement MUST sélectionner uniquement des actions actives.

#### Scenario: Désactiver, supprimer ou restaurer

- **WHEN** une action active est désactivée
- **THEN** elle passe dans Inactifs et peut être activée ou supprimée après confirmation
- **AND** la suppression retire son contenu de la base et place le Markdown en corbeille avec une identité de statut Delete
- **AND** la fiche habituelle reste accessible en lecture seule depuis la corbeille, avec une restauration vers Inactifs

### Requirement: Export unique des familles d’actions

L’export MUST se trouver à `/administration/export`. Les accès existants et l’ancienne adresse MUST mener à cette page. La corbeille MUST rester à `/actions/trash`. CAB MUST permettre de sélectionner et de prévisualiser une ou plusieurs des trois familles, puis d’appliquer l’export dans leurs dossiers. Les destinations MUST être conservées indépendamment dans PostgreSQL pour chaque administrateur.

#### Scenario: Export conjoint des deux familles

- **WHEN** plusieurs familles sont sélectionnées
- **THEN** l’export utilise chacune des destinations configurées et présente les conflits avant l’écriture

#### Scenario: Valeurs par défaut et réglage historique

- **WHEN** l’administrateur ouvre l’export sans réglage de destination
- **THEN** CAB propose `exports/mandates` et `exports/prompts` sous la racine d’état CAB
- **AND** CAB propose `integrations/templates` sous la racine du projet CAB enregistré si ce dossier existe et est autorisé, ou `exports/templates` sous la racine d’état CAB
- **AND** si un dossier commun historique existe, CAB propose ses sous-dossiers `mandates` et `prompts` sans déplacer les anciens fichiers
- **AND** les destinations individuelles déjà enregistrées sont reprises

#### Scenario: Ouvrir la destination d’une famille

- **WHEN** l’administrateur active la commande d’ouverture d’une destination depuis la Debian du serveur CAB
- **THEN** CAB demande l’ouverture de cette destination dans Nautilus
- **AND** CAB crée le dossier par défaut s’il manque en appliquant les permissions existantes

#### Scenario: Lancement local et contrôle des accès

- **WHEN** le lanceur Debian reçoit le lien d’ouverture
- **THEN** il fait valider l’autorisation à usage unique par CAB via le socket local et ouvre le chemin validé dans la session graphique
- **AND** l’autorisation respecte les permissions du poste et l’accès administrateur GNOME pour le dossier d’état protégé

### Requirement: Édition depuis les tableaux Actions

Les tableaux Mandats et Prompts MUST donner accès à l’édition des métadonnées et au document Markdown de chaque action.

#### Scenario: Modifier les métadonnées

- **WHEN** le développeur ouvre la fenêtre des métadonnées
- **THEN** il peut éditer le libellé, le périmètre et la version
- **AND** la validation conserve les valeurs sur disque et rafraîchit la projection
- **AND** un changement concurrent est signalé avant écrasement

#### Scenario: Ouvrir la fiche

- **WHEN** le développeur active la commande de modification ou le lien Code
- **THEN** CAB ouvre la même fiche Markdown

### Requirement: Édition du Markdown par section

CAB MUST permettre de consulter et d’éditer les sections Markdown des actions, en appliquant les contrôles de version et de révision du catalogue.

#### Scenario: Naviguer dans la fiche

- **WHEN** le développeur ouvre un onglet
- **THEN** le corps de la section d’un prompt ou d’un mandat commence par sa ligne de titre Markdown source, suivie du texte propre à cette section, à chaque profondeur
- **AND** les blocs de code délimités restent du contenu

#### Scenario: Valider une section modifiée

- **WHEN** le développeur demande l’enregistrement du Markdown
- **THEN** une fenêtre propose la version modifiable et les commandes Valider et Annuler
- **AND** Valider enregistre la plage affichée, titre et texte compris, conserve les autres sections et publie le Markdown avec la version confirmée
- **AND** Annuler rétablit la section avant la saisie sans écrire le document

#### Scenario: Ouvrir une action supprimée

- **WHEN** la fiche est ouverte depuis la corbeille
- **THEN** les sections restent consultables en lecture seule avec leur titre source

### Requirement: Compteurs persistés du catalogue Actions

CAB MUST conserver le nombre de mots et le nombre estimé de tokens de chaque mandat et prompt dans PostgreSQL. Le traitement de fond MUST initialiser les entrées existantes et recalculer les compteurs après création ou modification d’une révision Markdown. Le flux Electric MUST actualiser les listes ouvertes.

#### Scenario: Consulter un catalogue existant

- **WHEN** l’utilisateur ouvre un tableau des mandats ou des prompts
- **THEN** la première réponse de liste fournit les compteurs disponibles en base

#### Scenario: Modifier un document

- **WHEN** un prompt ou un mandat est créé ou une révision Markdown est enregistrée
- **THEN** le traitement de fond recalcule les deux compteurs du document
- **AND** les tableaux ouverts se mettent à jour via Electric

### Requirement: Édition intégrale du Markdown des actions

CAB MUST permettre de consulter et d’éditer l’intégralité du Markdown d’une action. L’enregistrement MUST réutiliser les contrôles de version et de révision du catalogue.

#### Scenario: Modifier le document entier

- **WHEN** l’utilisateur ouvre un mandat ou prompt depuis son bouton et modifie le texte complet
- **THEN** il peut parcourir tout le Markdown et enregistrer sa modification

#### Scenario: Annuler la modification

- **WHEN** l’utilisateur clique sur Annuler
- **THEN** l’éditeur se ferme et la fiche conserve le document qui précédait cette ouverture

### Requirement: Consolider les changes couverts par SCM et SCMP

Les prompts SCM et SCMP distribués MUST appliquer le même contrat de sélection, de reprise et de retrait. SCMP coordonne son exécution en mode piloté. Les deux prompts MUST inventorier les changes actifs et archivés, comparer leurs exigences et scénarios au canon et à l’objectif, puis choisir une seule cible cohérente. Une cible ambiguë ou réservée MUST être signalée avant toute écriture.

#### Scenario: Change actif compatible

- **WHEN** un change actif couvre de façon cohérente l’objectif
- **THEN** le prompt privilégie ce change et y consolide toutes les contributions pertinentes des changes actifs et archivés qui recouvrent le périmètre validé

#### Scenario: Archive couvrant exactement et exclusivement le périmètre

- **WHEN** aucune cible active ne convient et une archive couvre tout le périmètre validé sans exigence extérieure
- **THEN** le prompt MAY réutiliser cette archive comme cible unique selon le parcours CAB applicable
- **AND** s’il propose un nouveau change qui la remplace, le plan MUST prévoir le retrait de l’archive source selon les conditions de retrait du présent contrat

#### Scenario: Reprise partielle d’un change

- **WHEN** un change couvre une partie du périmètre validé ou comporte des éléments qui restent hors de ce périmètre
- **THEN** le prompt MUST reprendre dans la cible les exigences, scénarios, tâches et preuves pertinents dans le périmètre validé, en dédupliquant les éléments communs
- **AND** le change source MUST être conservé et indiquer les éléments repris, leur destination précise et son périmètre restant sans altérer ses tâches historiques ou sa contribution statistique

#### Scenario: Archives remplaçables

- **WHEN** le change cible reprend l’ensemble du périmètre encore applicable d’une archive
- **THEN** le prompt MUST préserver la provenance des exigences, tâches, preuves et contributions statistiques, et MAY proposer le retrait de l’archive en indiquant son chemin et celui du remplacement
- **AND** il MUST conserver l’archive si l’autorisation explicite, la couverture intégrale, les preuves ou les références nécessaires font défaut

#### Scenario: Retrait d’une archive après validation du remplacement

- **WHEN** le RUN a validé et archivé le remplacement à l’étape 9 et que le retrait précis est autorisé
- **THEN** le prompt MUST faire exécuter le retrait exclusivement à l’étape 10 Nettoyage, via le parcours CAB, et vérifier son reçu avant la Publication
- **AND** le prompt MUST NOT déplacer le retrait vers une autre étape ni faire retirer une archive partiellement reprise

#### Scenario: Aucune cible réutilisable

- **WHEN** aucun change actif compatible ou archive exacte ne peut servir de cible
- **THEN** le prompt MUST proposer un seul change, reprendre toutes les contributions pertinentes à l’objectif et construire les nouveaux deltas à partir du canon actuel
- **AND** il MUST conserver l’état des tâches héritées dont les preuves restent applicables et rouvrir celles dont les critères changent ou dont les preuves doivent être renouvelées

### Requirement: Purge confirmée des actions en corbeille

CAB MUST proposer dans la Corbeille une suppression définitive pour chaque prompt ou mandat de statut Delete. Le dialogue de confirmation MUST présenter l’identité et les éléments à supprimer. CAB MUST exiger une confirmation administrateur liée à l’état courant de ces éléments avant toute purge.

#### Scenario: Supprimer définitivement un prompt ou un mandat

- **WHEN** l’administrateur confirme l’aperçu d’une action en corbeille
- **THEN** CAB supprime l’entrée PostgreSQL et les fichiers Markdown et d’index propres à l’action
- **AND** CAB supprime les éléments Codex dont la propriété exclusive est prouvée, en préservant les composants partagés et les révisions de RUN
- **AND** la ligne disparaît de la Corbeille et le lien de détail ne résout plus l’action

#### Scenario: Annulation ou aperçu périmé

- **WHEN** l’administrateur annule ou l’inventaire a changé avant la confirmation
- **THEN** la demande de purge n’a aucun effet sur les éléments de l’action
- **AND** une confirmation ultérieure exige un aperçu courant

#### Scenario: Reprendre une purge interrompue

- **WHEN** la purge est interrompue après le retrait d’une partie des éléments
- **THEN** CAB conserve l’identité de corbeille jusqu’à la fin du nettoyage
- **AND** une nouvelle prévisualisation permet de terminer la purge des éléments restants

### Requirement: Cycle des intégrations exclusives des mandats

CAB MUST enregistrer les installations dédiées par compte déclaré. CAB MUST
vérifier le retrait des installations lors de la désactivation, puis leur
réinstallation lors de la réactivation. CAB MUST vérifier l’absence de ces
installations avant la purge et signaler les conflits en préservant les
éléments partagés ou modifiés.

#### Scenario: Désactiver puis réactiver un mandat

- **WHEN** un administrateur désactive puis réactive un mandat doté d’intégrations dédiées
- **THEN** CAB vérifie le retrait puis la réinstallation dans les comptes déclarés compatibles
- **AND** CAB ne publie la réussite d’une réconciliation qu’après vérification de l’état

### Requirement: Protection des mandats système

CAB, CABD, CABU, CCAB et PROMPT MUST rester protégés contre la désactivation,
la mise en corbeille et la purge. La protection MUST s’appliquer dans l’API,
et l’interface MUST masquer les commandes interdites.

#### Scenario: Protéger un mandat système dans tous les états

- **WHEN** un administrateur demande une désactivation, une mise en corbeille ou une purge pour un mandat système
- **THEN** CAB refuse la demande sans effet et conserve l’accès à la restauration ou à la réactivation selon son état

### Requirement: Trio d’intégration de chaque mandat

Chaque mandat MUST être associé à un Markdown, une commande, un skill et un
plugin. CAB MUST réutiliser les composants déclarés du corpus livré et
générer le trio propre aux autres mandats avec une identité stable. PROMPT
MUST figurer parmi les mandats système, avec son propre Markdown et son
trio de distribution existant.

#### Scenario: Créer ou réconcilier un mandat

- **WHEN** un mandat est créé ou qu’un mandat existant est réconcilié
- **THEN** CAB associe son Markdown à son trio déclaré ou généré
- **AND** CAB connaît l’état d’installation sur les comptes Codex compatibles déclarés

### Requirement: Mandat TED composable

CAB SHALL distribuer TED comme mandat de RUN. Son admission SHALL dépendre de ses propres prérequis, indépendamment des autres actions sélectionnées.

#### Scenario: Composition du RUN

- **WHEN** le développeur sélectionne TED avec des actions du RUN compatibles avec son cadrage
- **THEN** CAB conserve la révision du mandat TED et applique ses règles au RUN

#### Scenario: Contrat TED des nouveaux RUN

- **WHEN** un nouveau RUN sélectionne TED
- **THEN** l’admission MUST suivre le contrat du déploiement actif et de son report conditionnel
- **AND** les RUN déjà admis MUST conserver leur profil et leurs reçus

### Requirement: Distribution du mandat NV

CAB MUST distribuer NV, GIT et GITF comme mandats de RUN. Le protocole CAB MUST porter
les règles de versionnage. Les prompts de codage MAY y renvoyer et les
autres prompts MUST conserver leurs rôles documentaires propres.

#### Scenario: Mise à jour du catalogue existant
- **WHEN** CAB charge un paquet qui introduit NV
- **THEN** son catalogue présente NV et actualise les révisions d'origine concernées sans écraser un contenu personnalisé.

#### Scenario: Mise à niveau du catalogue existant
- **WHEN** CAB charge un paquet contenant les deux mandats
- **THEN** le catalogue expose GIT et GITF avec leurs périmètres et conserve les actions personnalisées.

### Requirement: Référence CAB active après évolution du corpus

CAB MUST faire pointer le contrat de coordination historique reconnu vers
le protocole distribué. L’index actif des mandats MUST publier la règle
commune d’atelier et de Nettoyage, en préservant ses entrées et leur ordre.
Les révisions des prompts et mandats modifiés MUST progresser.

#### Scenario: Catalogue déjà initialisé

- **WHEN** le catalogue contient une ancienne révision distribuée du contrat et un index actif ordonné localement
- **THEN** CAB MUST activer la référence au protocole et ajouter la règle à l’index sans modifier ses entrées

### Requirement: Ajout des prompts de nettoyage au catalogue installé

NCP et NCPP MUST figurer dans l’index distribué. CAB MUST ajouter les
deux entrées et leurs documents aux catalogues déjà initialisés en
préservant les entrées, l’ordre relatif et les états locaux.

#### Scenario: Mise à jour d’un catalogue existant

- **WHEN** CAB projette un catalogue initialisé avant la distribution des nouveaux prompts
- **THEN** CAB MUST publier les entrées manquantes sans réactiver une entrée supprimée ni écraser un document local divergent

### Requirement: Ajout des prompts de factorisation au catalogue installé
CAB MUST distribuer FCM en mode direct et FCMP en mode piloté et inscrire les deux codes dans l’index. Lors de la mise à jour des instances existantes, CAB MUST conserver les personnalisations ainsi que les états inactif et supprimé.

#### Scenario: Installation sur un catalogue déjà initialisé
- **WHEN** CAB charge un catalogue issu de la version distribuée précédente
- **THEN** les deux entrées sont résolubles et les documents distribués concernés sont mis à jour
- **AND** les documents divergents et les états locaux sont conservés

### Requirement: Distribution des prompts de reprise complète
CAB MUST servir RCF en mode direct et RCFP en mode piloté via l’index et le catalogue actif. La migration MUST conserver les variantes locales et leurs états.

#### Scenario: Catalogues existants
- **WHEN** CAB met à jour le catalogue distribué
- **THEN** les deux codes sont disponibles et les orientations distribuées sont actualisées

### Requirement: Distribution des prompts du parcours du projet

CAB MUST rendre IDP, SIP/SIPP, CSP/CSPP et DIC/DICP disponibles dans les
catalogues neufs et installés. Il MUST mettre à jour les révisions distribuées
d’origine reconnues de DOP/DOPP, EDP et GSCM/GSCMP, en préservant les
personnalisations, les suppressions locales et les autres entrées.

#### Scenario: Réconciliation d’un catalogue installé
- **GIVEN** un catalogue existant avec une révision d’origine de DOP et un DOPP personnalisé
- **WHEN** le nouveau paquet réconcilie le catalogue
- **THEN** les nouveaux codes libres apparaissent, DOP est actualisé et le DOPP personnalisé reste identique.

### Requirement: Mandat CAB de base des nouveaux RUN

Le service MUST inclure CAB une seule fois dans le cadrage initial de tout nouveau
RUN direct ou piloté. Le service MUST fixer la révision, le contenu et l’empreinte
du mandat CAB avant toute opération du RUN. Les mandats complémentaires MUST
conserver leurs contrôles d’autorisation, leur portée et leurs priorités.
L’admission MUST refuser l’absence d’une révision active utilisable de CAB.

#### Scenario: Ouvrir un RUN sous NV

- **WHEN** la demande d’ouverture fournit NV seul
- **THEN** le RUN fixe CAB et NV avec leurs révisions et conserve la version selon NV

#### Scenario: Répéter une ouverture

- **WHEN** la même demande d’ouverture est réémise pour le même RUN
- **THEN** le service restitue le RUN et ses révisions initiales, même après une révision du catalogue

#### Scenario: Reprendre un RUN historique

- **WHEN** un RUN antérieur reprend avec son cadrage enregistré
- **THEN** la reprise conserve le cadrage et les révisions enregistrés
- **AND** un ajout de CAB exige un amendement autorisé et traçable

### Requirement: Apparence du catalogue Actions

La barre principale MUST présenter Actions avant Administration. Le
catalogue MUST reprendre la disposition de Projets, avec le titre latéral
Actions et le bouton + à gauche. Le corps MUST présenter les onglets
Accueil, Mandats et Prompts dans cet ordre. Le menu latéral MUST présenter Corbeille.

#### Scenario: Consulter l’accueil Actions

- **WHEN** le développeur ouvre `/actions`
- **THEN** le formulaire de composition est affiché sous la navigation
- **AND** le corps de l’accueil MUST NOT afficher de titre principal « Actions »

#### Scenario: Consulter les listes Mandats et Prompts

- **WHEN** le développeur ouvre le tableau d’une famille
- **THEN** CAB présente les onglets Actifs et Inactifs et les tableaux usuels de CAB avec le style des onglets et des liens RUN des tableaux Sessions
- **AND** les tableaux affichent les colonnes Version, Mots et Tokens, avec un tiret quand la version manque
- **AND** chaque ligne présente les commandes iconographiques « Éditer les métadonnées » et « Modifier Mandat » ou « Modifier Prompts », avec un nom accessible et une indication au survol
- **AND** les commandes de statut correspondant à l’état de l’action restent accessibles

#### Scenario: Consulter et éditer une fiche Markdown

- **WHEN** le développeur ouvre la fiche d’un mandat ou d’un prompt
- **THEN** le code et le libellé apparaissent ensemble dans un titre de taille réduite et Version, Mots et Tokens figurent sur une ligne dédiée sans séparateur initial
- **AND** les titres ATX de niveaux 1 à 4 sont présentés par rangées d’onglets hiérarchiques de largeur homogène, avec les titres longs abrégés à environ douze caractères et visibles en entier au survol
- **AND** les onglets de chaque niveau occupent plusieurs rangées si la largeur du panneau est insuffisante
- **AND** l’éditeur de section affiche la ligne du titre Markdown source, exploite l’espace disponible et garde la commande d’enregistrement visible
- **AND** le bouton « Ouvrir » suivi du code de l’action précède les onglets
- **AND** l’éditeur intégral occupe l’espace disponible, permet le défilement vertical si nécessaire et présente Modifier et Annuler en bas

#### Scenario: Consulter la page Export

- **WHEN** l’administrateur ouvre l’export des actions
- **THEN** la colonne gauche d’Administration sélectionne Export et le formulaire distingue les trois destinations
- **AND** une icône d’ouverture au nom accessible précède chaque champ

### Requirement: Sélection indépendante des prompts et mandats à exporter

Pour chaque famille cochée parmi Prompts et Mandats, le formulaire d’Administration MUST afficher une liste déroulante permettant de choisir tous les documents exportables ou un seul document. Le choix MUST être indépendant pour chaque famille et lié à l’aperçu. Les actions en corbeille MUST être exclues.

#### Scenario: Exporter tous les documents d’une famille

- **WHEN** la famille est cochée et la valeur « Tous les prompts » ou « Tous les mandats » est choisie
- **THEN** CAB prévisualise le référentiel complet dans sa destination configurée

#### Scenario: Exporter un seul document

- **WHEN** un code de prompt ou de mandat est sélectionné
- **THEN** CAB prévisualise uniquement le fichier Markdown courant de ce code pour cette famille

#### Scenario: Combiner des choix distincts

- **WHEN** les deux familles sont cochées et un document unique est choisi pour l’une
- **THEN** l’aperçu couvre le document choisi dans sa famille et le choix indépendant de l’autre famille
- **AND** CAB demande un nouvel aperçu si un choix change après la prévisualisation

### Requirement: Autorité du cadrage TED initial

L’invocation explicite de TED MUST valoir autorisation pour les opérations TED admises par le cadrage du RUN. CAB MUST appliquer cette autorité à tous ses profils TED compatibles avec la cible déclarée.

#### Scenario: Effet TED inclus dans le cadrage

- **WHEN** une opération respecte l’identité, la cible, les droits et les chemins du mandat TED initial
- **THEN** CAB MUST produire les autorisations et plans techniques nécessaires sans exiger une nouvelle validation humaine.

#### Scenario: Effet TED hors cadrage

- **WHEN** la cible, les chemins ou les effets dépassent ceux du mandat
- **THEN** CAB MUST refuser l’opération et indiquer le périmètre divergent.
