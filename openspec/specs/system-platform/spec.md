# system-platform Specification

## Purpose
Installer CAB comme plateforme système indépendante des agents avec service
unique, persistance PostgreSQL et profils de codage autonomes.

## Requirements

### Requirement: Service et distribution système
CAB3 MUST être livré par recette Debian DIU, avec connecteurs et contrats
compatibles. Un seul cab.service root MUST superviser les briquesCAB etElectric
au démarrage machine. PostgreSQL MUST rester indépendant. Les agents MUST
rester clients et les règles métier MUST appartenir àDjango.

#### Scenario: Installation neuve
- **WHEN** le paquetCAB est installé
- **THEN** le Webbootstrap8790 est disponible sans créer la baseCAB ni lancer de session

### Requirement: Amorçage Web exclusif
La création initiale de la baseCAB et de toutes ses tables MUST résulter du
premier parcoursWeb authentifié validé. Elle MUST être idempotente. Une
installation configurée MUST reprendre automatiquement ; une erreur de base
MUST NOT devenir une réinitialisation.

#### Scenario: Premier parcours absent
- **WHEN** CAB n’a jamais été initialisé et personne ne valide le parcours
- **THEN** aucune activité métier ou collecte deRUN ne commence

### Requirement: Domaine transactionnel et autorisations
Django MUST porter règles, transactions, commandes etAPI décriteOpenAPI.
Les comptes et modèles MUST rester agnostiques, avec identités et droits
explicites. Une commande externe MUST conserver intention et reçus sans rejeu.
Aucun clientMCP ou Web MUST obtenir un accèsSQL ou un privilège root implicite.

#### Scenario: Réponse perdue
- **WHEN** l’effet d’une opération est incertain
- **THEN** l’identité et les protections restent conservées sans nouvelle exécution

### Requirement: Profils autonomes et reprise
Les codeurs pilotés MUST réaliser, tester, corriger et coordonner sous mandat
sans validation intermédiaire ; le parent MUST traiter seulement exceptions
et revue finale. Les sessions directes MUST utiliser les fonctions nécessaires
sans orchestrateur fictif. La reprise MUST préserverSID/RUN/mandats/baux/reçus.

#### Scenario: Mise à jour du service
- **WHEN** une bascule est autorisée à frontière sûre
- **THEN** CAB arrête, installe, redémarre et vérifie sans réarmer ni rejouer unRUN

### Requirement: Temps réel Electric autorisé
TanStack MUST utiliser la projection de suiviElectric après autorisationDjango.
Electric MUST rester un chemin de lecture ; les mutations MUST passer par
les commandesDjango. Les secrets et données d’un autre périmètre MUST NOT
être exposés par une shape.

#### Scenario: Sessions actives
- **WHEN** un événement deRUN autorisé est validé
- **THEN** sa projection apparaît dans l’interface parElectric et survit à une reconnexion sans double effet

### Requirement: Nettoyage et migration bornés
L’import MUST préserver les sources historiques et les protections incertaines.
Les intégrations obsolètes MUST être retirées uniquement après qualification
de leurs remplaçantes, avec sauvegarde et inventaire exact. La validation
MUST distinguer sources, tests, publication, installation et activation.

#### Scenario: Import répété
- **WHEN** la même source historique est importée deux fois
- **THEN** aucune opération n’est réexécutée et l’historique n’est pas dupliqué

### Requirement: Atelier temporaire des sessions pilotées

CAB MUST attribuer un atelier par RUN sous /tmp/cab à toute exécution de
test directe ou pilotée. CAB MUST réutiliser exclusivement une identité
d’atelier vérifiée et conserver les reçus durables hors de /tmp et la
protection des anciens effets incertains. Une migration autorisée d’un
ancien atelier MUST préserver les identités et les ateliers des pairs.

#### Scenario: Premier essai piloté

- **WHEN** le codeur demande son premier essai autorisé
- **THEN** CAB crée l’atelier isolé du RUN sous /tmp/cab

#### Scenario: Atelier disparu

- **WHEN** /tmp a été nettoyé alors qu’une opération reste incertaine
- **THEN** CAB conserve l’intention et les preuves, sans rejeu

#### Scenario: Ancien atelier dans les sources

- **WHEN** un ancien RUN possède un atelier dans les sources
- **THEN** CAB MUST refuser les nouvelles écritures de test dans cet atelier et conserver les preuves et les protections du RUN

### Requirement: Journalisation système configurable
cab.service MUST journaliser dansjournald avec niveau configurable dans
/etc/cab/cab.json parmiDEBUG/INFO/WARNING/ERROR/CRITICAL. Les événements
MUST identifier composant et contexte utile sans secret ou contenu de prompt.
Le rechargement du niveau MUST préserver les sessions et effets en cours.

#### Scenario: Diagnostic activé
- **WHEN** l’administrateur configureDEBUG et recharge le service
- **THEN** journalctl expose les diagnostics expurgés sans redémarrer lesRUN

### Requirement: Navigation Web TanStack
L’interface applicative MUST être rendue par React/TypeScript et TanStack.
Le bandeau MUST proposer Accueil vers / avec contenu vide, puis les liens textuels Actions, Administration, Agents, DevOps, Modèles et Projets dans cet ordre. DevOps MUST pointer vers /devops. La page Projets MUST conserver le suivi existant.

#### Scenario: Retour à l’accueil
- **WHEN** le visiteur utilise le bouton Accueil du bandeau
- **THEN** / est affiché avec son contenu vide et le bandeau reste accessible

#### Scenario: Accès à DevOps
- **WHEN** l’utilisateur active DevOps depuis le bandeau
- **THEN** la page /devops s’ouvre et le lien DevOps indique la zone active

### Requirement: Espace Modèles
CAB MUST proposer Modèles vers `/templates` entre DevOps et Projets. La page MUST reprendre la disposition de Projets, avec une colonne gauche sans bouton d’ajout. La colonne MUST présenter les modèles du catalogue et le lien Licences à son emplacement dans la navigation. Le menu horizontal MUST commencer par une Maison vers `/templates`.

#### Scenario: Accueil et navigation
- **WHEN** l’utilisateur ouvre `/templates`
- **THEN** la Maison est le seul lien horizontal
- **AND** les liens latéraux ouvrent leur fiche, y compris après un rechargement direct

#### Scenario: Fiches simples
- **WHEN** l’utilisateur ouvre un modèle en lecture seule
- **THEN** la fiche conserve la colonne gauche, affiche le nom du fichier et le lien Maison

#### Scenario: Accès aux licences
- **WHEN** l’utilisateur sélectionne Licences dans la colonne latérale, ou charge directement `/templates/licenses`
- **THEN** la fiche Licences s’affiche dans l’espace Modèles
- **AND** un accès à `/templates/license` redirige vers `/templates/licenses`

### Requirement: Consultation des modèles distribués
CAB MUST lire les modèles du dossier distribué et le document DEVOPS.md généré. Les fiches MUST afficher les sections dans l’ordre du fichier, avec des onglets après la Maison. Pour les modèles éditables, les administrateurs MUST pouvoir éditer chaque section et enregistrer avec « Enregistrer le Modèle ». Le bouton « Ouvrir <Nom du Modèle> » MUST ouvrir le document complet, y compris les modifications de sections en cours, dans une vue éditable par les administrateurs pour les modèles éditables.

#### Scenario: Rubriques Markdown
- **WHEN** l’utilisateur ouvre `/templates/agents.md`, `/templates/coding_rules.md` ou `/templates/devops.md`
- **THEN** les titres et sous-titres génèrent les groupes d’onglets avec la même hiérarchie que les prompts
- **AND** le panneau commence par la ligne de titre Markdown source, suivie du texte propre à la section sélectionnée, à chaque profondeur

#### Scenario: Rubriques de gitignore
- **WHEN** l’utilisateur ouvre `/templates/.gitignore`
- **THEN** les titres des blocs de commentaires génèrent les onglets
- **AND** le panneau affiche le bloc de commentaires du titre source, suivi des motifs d’exclusion correspondants
- **AND** les onglets occupent plusieurs rangées si la largeur du panneau est insuffisante

#### Scenario: Enregistrer un exemple de projet
- **WHEN** un administrateur enregistre une modification depuis les sections ou la vue intégrale
- **THEN** CAB enregistre le document complet dans son état persistant et le sert au prochain chargement
- **AND** les autres sections sans modification et le modèle d’origine du paquet restent intacts

#### Scenario: Révision concurrente
- **WHEN** un administrateur enregistre à partir d’une empreinte qui ne correspond plus au modèle courant
- **THEN** CAB refuse l’écriture et l’éditeur conserve le brouillon

#### Scenario: Droits sur les modèles
- **WHEN** un acteur authentifié sans droit d’administration demande une écriture
- **THEN** CAB refuse la requête et conserve le modèle courant

### Requirement: Espace DevOps

L’espace DevOps MUST reprendre la disposition de Projets, avec une colonne gauche sans bouton d’ajout et un menu horizontal. Sa colonne gauche MUST proposer Base de Données, Docker, Frameworks, Langages, Projets, Système et Tests, dans cet ordre et avec un lien par rubrique. Le menu horizontal MUST commencer par une icône Maison accessible qui ouvre /devops, sauf dans le menu Paquets où elle ouvre `/devops/system/packages`. Sur /devops, la Maison MUST être l’unique entrée horizontale.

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
- **THEN** le menu horizontal propose Maison puis Paquets, qui ouvre `/devops/system/packages`

#### Scenario: Naviguer dans les paquets
- **WHEN** l’utilisateur ouvre Paquets ou accède directement à un inventaire de paquets
- **THEN** les liens APT, Github et Flatpak s’affichent dans cet ordre et pointent vers `/devops/system/packages/apt`, `/devops/system/packages/github` et `/devops/flatpak/packages/flatpak`
- **AND** la rubrique Système et le lien de la source courante indiquent la sélection

#### Scenario: Revenir à l’accueil Paquets
- **WHEN** l’utilisateur active Maison sur l’accueil Paquets ou dans un catalogue APT, Github ou Flatpak
- **THEN** le portail affiche `/devops/system/packages` avec Maison sélectionnée

#### Scenario: Accéder directement à Flatpak
- **WHEN** l’utilisateur ouvre `/devops/flatpak`
- **THEN** le portail ouvre `/devops/flatpak/packages/flatpak` avec la même navigation que dans Paquets

#### Scenario: Ouvrir les réglages des projets

- **WHEN** un utilisateur active Projets dans le menu DevOps ou ouvre directement `/devops/projects`
- **THEN** la rubrique Projets indique la sélection et le menu horizontal conserve la Maison vers `/devops`
- **AND** les administrateurs accèdent aux réglages POSIX, à leur réactualisation et à la licence par défaut avec les contrôles d’accès existants
- **AND** la page MUST NOT afficher les sections « Associations Web–Codex » et « Projets à résoudre »

#### Scenario: Suivre un ancien lien vers les réglages des projets

- **WHEN** un utilisateur ouvre `/administration/projects`
- **THEN** le portail redirige vers `/devops/projects`

### Requirement: Administration de la configuration
L’administration authentifiée MUST permettre
l’édition validée de /etc/cab/cab.json avec secrets masqués, sauvegarde et
contrôle de révision. Les paramètres techniques MUST attendre le redémarrage,
tandis que le niveau de journalisation MUST être rechargeable sans interruption.

#### Scenario: Paramètre technique modifié
- **WHEN** l’administrateur enregistre une nouvelle configuration technique
- **THEN** le fichier est sauvegardé atomiquement, le besoin de redémarrage est affiché et les sessions conservent leur configuration active

### Requirement: Préférences globales d’affichage persistantes
La page /administration/interface MUST proposer les boutons moins/plus pour les
polices globales. Le bandeau MUST conserver un bouton clair/sombre à côté d’API. Les valeurs validées MUST être enregistrées
dans PostgreSQL dans une table configuration puis restaurées au chargement.
Ces préférences de présentation MUST NOT donner accès aux paramètres privés.
Avant initialisation, leur changement MUST rester temporaire sans créer de base.

#### Scenario: Retour dans l’interface
- **WHEN** une taille et un thème ont été enregistrés puis la page est rechargée
- **THEN** la taille s’applique globalement et le thème est restauré depuis configuration

### Requirement: Catalogue et création de projets
Le catalogue MUST conserver les projets dans PostgreSQL et préserver leurs identités et relations. `/projects` MUST fournir une liste et un bouton d’ajout. L’administrateur MAY créer un projet ou ajouter un dossier existant, sans écrasement ni rejeu d’une création incertaine.

#### Scenario: Création d’un projet
- **WHEN** un administrateur valide le nom et le dossier d’un nouveau projet
- **THEN** le projet est conservé dans projects, son dossier utilise les UID/GID configurés et il apparaît sélectionné dans la liste de gauche. Avant de déclarer le projet prêt, CAB MUST créer `project.env` sous le compte propriétaire, avec le nom public, l’identifiant public lorsqu’il est disponible et la politique de version initiale. Le nom MUST respecter les règles du champ `PROJECT_NAME`. Aucun fichier existant ne peut être écrasé.

#### Scenario: Chemin choisi et projet existant
- **WHEN** un administrateur crée ou ajoute un projet et saisit ou sélectionne un chemin absolu
- **THEN** CAB conserve ce chemin dans PostgreSQL ; le chemin par défaut est la racine configurée suivie de l’identifiant si aucun chemin n’est fourni.

#### Scenario: Page individuelle
- **WHEN** un projet de la liste est sélectionné
- **THEN** /projects/<ID> affiche uniquement le projet demandé et son lien reste sélectionné après rechargement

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

### Requirement: Origines Web configurables sans couplage machine
CAB MUST lire web_allowed_hosts et web_csrf_trusted_origins dans la configuration
JSON de l’hôte, sans nom de machine ou domaine Tailscale codé dans le programme.
Un proxy publiant une origine configurée MUST permettre l’authentification.
La validation du cookie, du jeton CSRF et des origines MUST rester active.

#### Scenario: Publication par proxy
- **WHEN** une requête de connexion porte une origine autorisée et un jeton valide
- **THEN** l’authentification est traitée même si le proxy utilise un autre Host interne

#### Scenario: Origine étrangère
- **WHEN** un formulaire porte une origine non autorisée ou ne fournit pas de jeton
- **THEN** CAB refuse la requête sans authentifier le compte

### Requirement: Administration par sections et menus latéraux

Projets MUST disposer d’un menu latéral au bord gauche, sans marge extérieure. L’administration MUST proposer ses sections sous les routes /administration/agents, /administration/database, /administration/binaries, /administration/git, /administration/interface, /administration/update et /administration/web-server. /administration/database MUST permettre d’accéder aux paramètres de base de données.

#### Scenario: Navigation entre paramètres
- **WHEN** l’administrateur sélectionne une section dans la barre gauche
- **THEN** la route anglaise correspondante affiche ses seuls paramètres et le menu reste visible
- **AND** le menu Administration MUST NOT proposer la rubrique Projets

### Requirement: Inventaire des agents et des configurations MCP
L’administration MUST afficher, pour OpenCode et Codex CLI, le chemin absolu,
l’état et la version du binaire disponible, ainsi que les chemins et états des
configurations MCP des comptes CAB. Seuls noms et états des déclarations MCP
MUST être exposés, sans secrets ni commandes. Un MCP déclaré MUST NOT être
présenté comme connecté sans preuve ; aucune session ou serveur MCP n’est lancé.

#### Scenario: Agents installés et MCP désactivé
- **WHEN** les binaires et leurs configurations sont présents
- **THEN** leurs versions et chemins sont visibles et un MCP désactivé est distingué d’un MCP déclaré dont la connexion reste non vérifiée

### Requirement: Chemins des agents modifiables à chaud
Les chemins opencode_binary, codex_binary, opencode_mcp_config et codex_mcp_config
MUST être absolus ou vides pour la détection automatique et modifiables à chaud.
La commande --version MUST être bornée et exécutée sous l’UID propriétaire,
sans élever les droits d’un binaire utilisateur.

#### Scenario: Chemin remplacé
- **WHEN** un chemin absolu absent est enregistré
- **THEN** l’inventaire indique son absence sans installer ni lancer de session

### Requirement: Paramètres techniques répartis
La section database MUST afficher les paramètres PostgreSQL et de réplication,
avec secrets masqués conservés. La section projects MUST porter les trois
réglages POSIX. La section web-server MUST porter web_public_urls,
web_allowed_hosts et web_csrf_trusted_origins, la journalisation et les paramètres
internes Electric. Les paramètres techniques MUST rester appliqués au redémarrage.

#### Scenario: Enregistrement dans une section
- **WHEN** un administrateur sauvegarde des paramètres techniques valides
- **THEN** seuls les champs de cette section sont modifiés et le besoin de redémarrage est affiché

### Requirement: Déclaration des URLs publiques
web_public_urls MUST contenir des origines HTTP/HTTPS exactes. Leurs noms MUST
alimenter les hôtes Django autorisés, sans créer de proxy, de virtual host système
ni de confiance CSRF implicite.

#### Scenario: URL de publication enregistrée
- **WHEN** une URL de virtual host et une origine CSRF de confiance valides sont enregistrées
- **THEN** elles sont conservées dans le JSON et activées au redémarrage sans désactiver la protection CSRF

### Requirement: Accès aux parents des ateliers directs
Les parents partagés .cab-tests/<change> nouvellement créés par le service MUST
utiliser le groupe du projet et le mode0770, avec setgid pour l'héritage.
La reprise MUST préserver les modes existants et demander à l'OS l'accès effectif.
Elle MUST NOT refuser un parent à cause de son mode ou de son propriétaire POSIX.
Les chemins liés ou divergents MUST rester refusés pour préserver l'intégrité.
Les dossiers RUN et reçus existants MUST être conservés sans rejeu.

#### Scenario: Parent du service inaccessible au codeur
- **WHEN** un atelier existe avec des modes différents mais un accès OS suffisant
- **THEN** CAB le reprend sans chmod, sans chown et sans changer ses reçus ; un refus OS est diagnostiqué sans réparation de droits

#### Scenario: Parent non sûr
- **WHEN** le parent est un lien symbolique ou son chemin canonique diverge
- **THEN** CAB refuse la préparation sans changer les droits de la cible

### Requirement: Réconciliation propriétaire après archivage
Le propriétaire d’un RUN direct WORKING ou FINALIZATION_PENDING MUST pouvoir appeler run.reconcile_archive
avec project_id, run_id, archive_path et expected_framing_digest. Seuls les chemins
du change disparu MUST être remplacés par son archive datée canonique. La commande
MUST refuser un cadrage périmé, un autre change, une source encore présente, une
opération non terminale ou un bail détenu. Aucun autre champ métier n’est amendable.

#### Scenario: Archivage suivi d’un nouveau test
- **WHEN** le propriétaire soumet l’archive exacte d’un change déplacé et le digest courant
- **THEN** les chemins et la révision sont actualisés avec un événement d’audit, et une nouvelle requête distincte peut être admise

#### Scenario: Réconciliation répétée
- **WHEN** le même appel est répété après une réponse perdue
- **THEN** le résultat précédent est reconnu sans second amendement ou événement

#### Scenario: Protection des effets et identités
- **WHEN** une réconciliation est demandée alors qu’un effet est en cours ou inconnu
- **THEN** CAB refuse et conserve les protections ; les SID, RUN, génération, gel natif, métriques et reçus restent inchangés

#### Scenario: Anciens chemins absents réinscrits après rattachement

- **WHEN** l’étape Archivage est reprise après un rattachement attesté et les anciens chemins absents ont été réinscrits pour corriger l’index
- **THEN** CAB admet les contrôles si chacun de ces chemins correspond à son emplacement archivé toujours cadré.
- **AND** CAB utilise les seules preuves de la révision courante.

### Requirement: Diagnostics MCP corrélés
Les appels MCP d’exécution et de lecture MUST conserver les codes d’erreur publics
et le request_id. Une réponse d’admission perdue MUST rester non confirmée ; une
lecture absente MUST être distinguée d’une opération UNKNOWN. Aucun diagnostic
MUST déclencher de retry d’exécution ou révéler des secrets.

#### Scenario: Reçu absent
- **WHEN** la lecture authentifiée retourne not-found
- **THEN** le client rapporte NOT_FOUND avec l’identité demandée sans relancer la commande

### Requirement: Amorçage CSRF unique du client Web
Le client Web MUST établir son premier cookie CSRF par une seule requête de
santé avant les lectures concurrentes et utiliser le cookie courant pour les
mutations. Il MUST conserver la protection CSRF et MUST NOT rejouer une mutation
après un refus. Ce correctif MUST rester indépendant du compte et de l’hôte.

#### Scenario: Première connexion après chargement parallèle
- **WHEN** les préférences et la santé sont demandées sans cookie préalable
- **THEN** un seul amorçage précède ces lectures et la connexion utilise le jeton correspondant au cookie courant

### Requirement: Runtimes publics lisibles par les clients
L’installation Debian MUST rendre les runtimes publics vérifiés utilisables par
les comptes clients non root : dossiers0755, fichiers0644 ou0755 lorsqu’ils sont
exécutables. Cette normalisation MUST être indépendante de l’umask et limitée au
staging public avant remplacement, sans suivre de lien ou toucher les états privés.

#### Scenario: Installation sous umask privée
- **WHEN** une archive publique contenant des modes restrictifs est installée sous umask0077
- **THEN** un autre UID peut importer les modules et lancer les exécutables publics, tandis que la configuration privée conserve ses droits

#### Scenario: Archive altérée
- **WHEN** l’empreinte de l’archive ne correspond pas au manifeste
- **THEN** l’installation refuse avant extraction et conserve le runtime existant

### Requirement: Finalisation CABU locale du paquet
postinst MUST appeler une finalisation commune après démarrage et contrôle du
service. Elle MUST enregistrer un reçu durable et actualiser les intégrations
configurées sans invoquer APT, dpkg, cab update ou un téléchargement. cab update
MUST réutiliser ce reçu sans doubler les effets de postinst.

#### Scenario: Mise à jour Debian par DIU
- **WHEN** le paquet est installé directement par APT ou DIU
- **THEN** les intégrations et le reçu CABU sont finalisés sans réinstallation récursive

#### Scenario: Reprise d’une finalisation
- **WHEN** une finalisation identique est rappelée
- **THEN** les étapes terminées ne sont pas répétées et les erreurs restent explicites

### Requirement: Distribution des extensions Codex par compte configuré
Le paquet MUST fournir plugins CAB/CCAB/CABU, leurs skills et commandes dans son
payload commun. La finalisation MUST les activer pour les seuls UID configurés,
root compris, avec sauvegarde et préservation des extensions tierces. Elle MUST
conserver SID, RUN, générations, gel et effets protégés, sans relancer les sessions.

#### Scenario: Compte Codex configuré
- **WHEN** le paquet est actualisé pour un compte déclaré
- **THEN** ses trois plugins, leurs skills et commandes sont disponibles sans toucher ses autres extensions

#### Scenario: Bootstrap non validé
- **WHEN** le paquet est installé sur une machine CAB non initialisée
- **THEN** les effets par compte sont reportés sans créer de base ou session avant validation Web

### Requirement: Blocs Agents et états observés
Administration Agents MUST présenter OpenCode et Codex côte à côte, adaptés au
mobile. Le nom MUST être gras et vert si installé, rouge sinon. Les processus et
transports MCP MUST avoir une pastille verte si attestés, rouge sinon avec état
non vérifié lorsque nécessaire. Chemins binaire et connecteur MUST être non éditables.

#### Scenario: Binaire présent sans processus
- **WHEN** le binaire est installé mais aucun processus correspondant n’est observé
- **THEN** le nom est vert et la pastille d’activité est rouge, avec version et chemin installés

#### Scenario: Connecteur local relié
- **WHEN** les extrémités stdio d’un processus CAB MCP ont des pairs ouverts
- **THEN** la connexion du transport est signalée sans confondre déclaration et connexion

### Requirement: Releases GitHub quotidiennes
CAB MUST conserver un cache de versions GitHub consulté une fois par jour UTC
à horaire aléatoire persistant, dans cab.service. Les clés facultatives
opencode_release_repository et codex_release_repository MUST désigner owner/repo.
La page MUST afficher la version disponible si différente, sans accès Web à son
chargement ni installation automatique ; un échec MUST conserver la valeur connue.

#### Scenario: Rechargements de page
- **WHEN** l’administrateur recharge Agents plusieurs fois dans la journée
- **THEN** le cache est affiché sans multiplier les consultations GitHub

### Requirement: Administration sans chemin de configuration technique

Le stockage et les droits de la configuration de CAB MUST rester identiques en parcourant les sous-pages Administration et pendant la modification de leurs réglages.

#### Scenario: Navigation dans l’administration

- **WHEN** une sous-page Administration est ouverte
- **THEN** ses réglages restent utilisables dans la limite des droits de la session

### Requirement: Entités persistantes de coordination
CAB MUST disposer des tables projects, runs, sessions et changes, avec données
et configuration JSON propres. La migration MUST conserver les identifiants,
SID, générations, mandats, reçus et clés étrangères existants. Une session native
MAY être associée à plusieurs RUN ; chaque RUN MUST référencer son projet, sa
session connue et son change, sans inventer d’identité native absente.

#### Scenario: Migration des RUN existants
- **WHEN** le schéma normalisé est appliqué à une base existante
- **THEN** les relations session/change sont reprises sans changer les identités ou les protections des RUN

### Requirement: Étapes et tâches du tableau des sessions

Le tableau MUST afficher les étapes validées et les tâches validées. Les nouveaux RUN MUST
employer douze étapes dans cet ordre : Initialisation, Prévol, Analyse, Cadrage,
Spécification, Lecture du skill Version, Implémentation, Vérifications, Revue,
Archivage, Statistiques et Clôture. Les RUN historiques MUST conserver le sens
de leurs onze étapes. Le propriétaire MUST pouvoir reculer. Une étape absente
MUST rester non renseignée. Les compteurs MUST venir du tasks.md canonique.

#### Scenario: Position et avancement distincts
- **WHEN** la position déclarée ou les cases du tasks.md changent
- **THEN** la projection reflète ces données et elles ne valident ni l’accusé du skill ni le gate terminal.

#### Scenario: Avancements simultanés dans des worktrees distincts
- **WHEN** deux RUN observent des états différents de tasks.md dans leurs racines d’écriture
- **THEN** CAB MUST projeter le compteur de chacun dans sa propre ligne et diffuser ses changements sans rechargement.

### Requirement: Détail du RUN lié au change

Un clic sur le RUN MUST ouvrir /projects/<project_id>/runs/<run_id>. La page MUST
afficher identité, état, change, SID, étape, phase, activité observée, mandat, gate,
demandes indécises, jalon prouvé, attente, blocages et les étapes du cycle propre
au RUN. Elle MUST montrer les tâches du change et leur provenance. Une donnée
absente MUST rester Non observé ou Non renseigné.

#### Scenario: Change archivé ou indisponible
- **WHEN** la page du RUN est consultée
- **THEN** les tâches proviennent du change unique actif ou archivé ou sont signalées indisponibles sans lecture hors projet.

#### Scenario: Tâche modifiée pendant la consultation
- **WHEN** le libellé, l’ordre ou l’état d’une tâche du RUN change dans la racine vérifiée
- **THEN** CAB MUST diffuser la modification au détail du RUN ouvert, y compris si le compteur reste identique.

### Requirement: Tâches mémorisées par change
La table change_tasks MUST conserver chaque tâche avec son change, identité de
source, libellé, état, ordre, ligne, empreinte et date d’observation. tasks.md MUST
rester la source de vérité. Une tâche retirée du fichier MUST être conservée comme
inactive ; un fichier indisponible MUST NOT effacer les observations antérieures.

#### Scenario: Cases modifiées et tâche retirée
- **WHEN** tasks.md est actualisé puis observé
- **THEN** les tâches et compteurs sont actualisés atomiquement, les tâches retirées restent mémorisées et aucun gate du RUN n’est validé par les cases

#### Scenario: Provenance isolée et indisponibilité
- **WHEN** le RUN possède un worktree
- **THEN** CAB MUST observer ses tâches indépendamment du change canonique partagé
- **AND** CAB MUST conserver la dernière observation avec son état si la source est momentanément indisponible.

### Requirement: Agents distincts au menu horizontal
La page /agents MUST figurer après Administration dans le bandeau et MUST quitter
le menu latéral Administration. L’ancien lien /administration/agents MUST rester
compatible. OpenCode, Codex CLI et Codex intégré MUST avoir trois blocs distincts,
avec leurs binaires/versions installés et profils Codex partagés sans confusion.

#### Scenario: Codex intégré actif sans CLI actif
- **WHEN** seul le binaire Codex du bureau est démarré
- **THEN** son bloc indique l’activité et le CLI reste distinct, sans dupliquer ni modifier les profils

### Requirement: Connexions MCP Unix observées par client
La détection MCP MUST supporter pipes et sockets Unix, vérifier les pairs du
transport et les rattacher au programme parent. Elle MUST NOT lire de flux,
reconnecter un client ou créer une session pour l’observer. Un contrôle impossible
MUST rester non vérifié ; le codeur en cours MUST conserver ses identités et effets.

#### Scenario: OpenCode relié par sockets Unix
- **WHEN** OpenCode et son connecteur ont leurs extrémités ouvertes
- **THEN** le bloc OpenCode passe connecté sans être faussement rouge à cause du type socket

### Requirement: Canal de releases OpenCode2
Le contrôle quotidien MUST sélectionner les releases stables2.x d’OpenCode,
sans utiliser une release1.x désignée Latest comme version disponible de ce canal.
La sélection MUST ignorer brouillons/prereleases et conserver un cache en cas d’échec.

#### Scenario: Latest pointe vers1.x
- **WHEN** une release2.x existe dans la liste GitHub
- **THEN** le cache disponible affiche cette branche2, sans réinstaller le binaire

### Requirement: Liens par identifiant métier du projet
Le catalogue MUST conserver un identifiant métier unique et utiliser cet ID dans
/projects/<identifier>, par exemple /projects/pixs. Les PK internes et relations
MUST rester inchangées ; les anciens liens par PK MUST rester compatibles et
être remplacés par l’adresse canonique. La lecture de PROJECT_ID MUST rester
locale, filtrée et littérale, sans exécuter project.env ni exposer d’autres valeurs.

#### Scenario: Projet Pixs existant
- **WHEN** le projet Pixs est sélectionné ou son ancien lien est ouvert
- **THEN** /projects/pixs présente le même projet et utilise la même identité interne pour les protocoles CAB

#### Scenario: Identifiant ambigu
- **WHEN** des projets déclarent le même identifiant ou une valeur non littérale
- **THEN** aucune nouvelle identité ambiguë n’est inventée, et les PK et anciens liens sont préservés

### Requirement: Résolution publique ciblée des sources Codex
CAB MUST proposer native.locate sans création de RUN et permettre native.bind
sans source_file lorsque le stockage natif standard est résoluble. Le compte
POSIX authentifié MUST déterminer la racine par défaut, avec CODEX_HOME explicite
compatible. Aucun compte ni chemin d’utilisateur particulier ne doit être fixé.

#### Scenario: Prévol sans RUN
- **WHEN** un client autorisé indique son projet et son SID
- **THEN** CAB consulte en lecture seule l’index natif pour ce seul SID sous son UID, ou à défaut d’index les seuls noms du jour UUIDv7, puis vérifie le fichier exact par propriétaire/SID/projet, sans contenu de conversation ni écriture

#### Scenario: Candidat absent ou ambigu
- **WHEN** le candidat exact manque, est multiple, lié, non régulier, d’un autre propriétaire ou d’une autre identité
- **THEN** CAB refuse avec un diagnostic stable, sans choisir une autre conversation ni parcourir leur contenu

#### Scenario: Liaison compatible et répétable
- **WHEN** une source explicite valide est fournie ou une résolution automatique réussit
- **THEN** CAB conserve SID, RUN, génération et reçus, accepte la répétition identique sans nouvel effet et refuse un remplacement non autorisé par l’index

#### Scenario: Client ancien déjà chargé
- **WHEN** le client MCP antérieur ne connaît pas encore la nouvelle signature
- **THEN** le CLI public permet la résolution puis la liaison, sans arrêter le client ni rejouer les tests

#### Scenario: Journal repris pour le même SID
- **WHEN** le journal actif indexé a changé et le codeur demande resume=true
- **THEN** CAB exige RUN en travail non gelé, aucun effet ni période ouverte, vérifie ancienne et nouvelle liaisons, conserve l’historique et SID/RUN/génération, puis utilise le fichier indexé sans rejouer de test

### Requirement: Statistiques bornées et propres au change
CAB MUST persister des périodes début/fin liées au change, au RUN et à la session
native. Chaque SID MUST avoir au plus un contexte de mesure actif ; le codeur
MUST pouvoir basculer en autonomie sans validation intermédiaire. Un change MUST
agréger plusieurs RUN et plusieurs sessions sans doubler les compteurs partagés.

#### Scenario: Deux changes successifs dans le même SID
- **WHEN** le codeur commence la mesure du second change
- **THEN** CAB ferme le premier contexte et ouvre le second à une frontière commune, sans attribuer le total antérieur au second

#### Scenario: Reprise et plusieurs sessions
- **WHEN** un change reprend dans un autre RUN ou se réalise dans plusieurs sessions
- **THEN** CAB conserve toutes ses périodes distinctes et agrège seulement les écarts prouvés, sans additionner des totaux de session ni doubler les périodes

#### Scenario: Source ou mesure insuffisante
- **WHEN** une borne manque, la source change, un compteur recule ou une mesure n’est pas attribuable
- **THEN** la mesure reste explicitement indisponible et les anciennes valeurs de session ne servent pas de remplacement

#### Scenario: Reçu répété et clôture
- **WHEN** le même début/fin est répété ou le RUN est gelé puis clôturé
- **THEN** aucune période n’est réouverte ou comptée deux fois et seule sa période active est fermée

#### Scenario: Export individuel
- **WHEN** les statistiques d’un change sont exportées pour SGS
- **THEN** la contribution comporte ses bornes, RUN/SID, écarts et preuves de couverture, sans contenu de conversation ni total d’une session partagé comme total du change

#### Scenario: Compteurs natifs anciens
- **WHEN** aucun compteur natif n’a été actualisé pendant la période ou une borne temporelle manque
- **THEN** CAB indique une mesure indisponible plutôt qu’une consommation nulle, y compris en lecture de périodes anciennes

### Requirement: Statistiques de change prises en charge par CAB
Les rapports locaux STATISTICS.md des changes MUST rester la seule source de
vérité. CAB MUST les projeter dans PostgreSQL, avec historique et métriques
complètes sans inventer de valeur absente. CAB MUST gérer les générations de fin
et les globaux sans rédaction LLM ; le prompt SGS autonome MUST être retiré.

#### Scenario: Édition locale
- **WHEN** un change ou ses statistiques sont modifiés localement
- **THEN** la projection PG est synchronisée rapidement dans le sens local vers base, avec rattrapage quotidien aléatoire au plus24h pour toutes les sources

#### Scenario: Fin de change et global absent
- **WHEN** un change est archivé ou l’inventaire des sources est complet sans global
- **THEN** CAB génère ou amende ses rapports et le global automatiquement, conserve les sources manuelles et signale les lacunes sans dépendre du LLM

#### Scenario: Exclusion mutuelle et migration
- **WHEN** des opérations statistiques concurrentes sont demandées
- **THEN** CAB les sérialise dans PostgreSQL, conserve les effets incertains protégés et ne crée aucun verrou fichier ni moteur autonome contournant CAB

#### Scenario: Change ouvert sans codage
- **WHEN** un change ouvert n’a encore accueilli aucune session de codage
- **THEN** l’absence de STATISTICS.md est normale, aucun fichier individuel n’est créé et cet état ne constitue pas une lacune statistique

### Requirement: Empreinte distincte du code et des statistiques
L’empreinte de validation du code MUST exclure les STATISTICS.md générés du projet
et de ses changes, protégés par leurs propres empreintes. Elle MUST conserver
les chemins cadrés et représenter explicitement l’absence d’un fichier supprimé,
sans le recréer ni accepter silencieusement une autre source.

#### Scenario: Fichier cadré supprimé
- **WHEN** un fichier cadré est supprimé dans le périmètre autorisé
- **THEN** son absence modifie l’empreinte de façon stable, l’atelier ne monte ni ne recrée ce chemin et conserve les refus de chemins ou liens non sûrs

### Requirement: Clôture historique explicite sur preuves
CAB MUST permettre au propriétaire d'un RUN direct WORKING ou à un administrateur
de prévisualiser puis confirmer une clôture historique sur archive datée unique.
La confirmation MUST inclure le digest des preuves calculé par CAB, un reçu stable,
une référence d'autorisation développeur explicite et une justification.

#### Scenario: Archive complète sans reçus modernes
- **WHEN** une confirmation autorisée correspond aux preuves inspectées
- **THEN** le seul RUN ciblé devient CLOSED à l'étape11 avec reçu historique et audit

#### Scenario: Confirmation répétée
- **WHEN** le même reçu et les mêmes paramètres sont présentés après perte de réponse
- **THEN** CAB renvoie le reçu initial sans autre effet ; un contenu différent est refusé

#### Scenario: Preuve modifiée ou effet inconnu
- **WHEN** une preuve change après inspection ou une protection est encore active
- **THEN** CAB refuse et conserve l'état, les reçus et les protections

### Requirement: Protection des preuves historiques
CAB MUST vérifier source active absente, proposal/tasks/review non vides,
tâches présentes toutes cochées et STATISTICS.md local lisible.
CAB MUST refuser maintenance, effet non terminal ou inconnu, bail détenu,
période ouverte, archive ambiguë, chemin non sûr et preuves périmées.

#### Scenario: Période ouverte ou archive incomplète
- **WHEN** une période n'est pas terminée ou une tâche est encore décochée
- **THEN** la clôture est refusée sans modifier le RUN

#### Scenario: Archive documentaire dans un worktree du dépôt

- **WHEN** un administrateur local inspecte une archive en worktree avec un reçu distinct
- **THEN** CAB MUST vérifier le rattachement du worktree détaché au commit livré, les tâches et les empreintes des fichiers attestés
- **AND** CAB MUST vérifier les qualifications et les preuves de publication et d’installation de la livraison.

### Requirement: Provenance et limites de la régularisation
Le reçu et l'audit MUST distinguer CLOSED historique d'une acceptation normale.
Tests et livraison MUST rester documentaires, sans qualification rétroactive.
CAB MUST conserver SID, RUN, génération, mandat, gel et anciens reçus ; il MUST NOT
inventer de reçu de test ou rejouer un travail. Les statistiques MUST rester
sous la responsabilité du service CAB.

#### Scenario: Ancienne exécution non démarrée
- **WHEN** un RUN archivé régularisé possède un reçu FAILED_TO_START
- **THEN** il reste inchangé et le reçu de clôture indique normal_acceptance=false

#### Scenario: Livraison réalisée par un RUN distinct

- **WHEN** la clôture documentaire est confirmée sur les preuves d’une livraison effectuée par un autre RUN
- **THEN** le reçu MUST identifier ce RUN et cette livraison et conserver le statut documentaire du RUN couvert
- **AND** CAB MUST revérifier les preuves et effectuer uniquement la clôture administrative.

### Requirement: Évaluation et clôture automatique sur preuves
CAB MUST réévaluer les RUN après observation des sources et au démarrage.
Il MUST fermer automatiquement un RUN seulement si sa revue finale acceptée
est valide, son archive unique complète et ses effets résolus. Les périodes
ouvertes, baux, maintenance et effets inconnus MUST bloquer la clôture.
L'absence de tâches ou leur accomplissement seul MUST NOT valoir acceptation.

#### Scenario: Archive et revue valides
- **WHEN** un RUN accepté possède archive complète et preuves courantes
- **THEN** CAB produit les statistiques et le reçu de clôture, puis affiche CLOSED et étape11

#### Scenario: Preuve périmée ou effet inconnu
- **WHEN** le code a changé depuis l'acceptation ou un effet reste inconnu
- **THEN** CAB conserve les protections et expose les motifs sans rejeu

### Requirement: Services et imports réévalués sans déduction
CAB MUST distinguer état et protection d'import. Il MAY rétablir la clôture
et l'étape11 d'un import si snapshot chiffré intègre, identité et preuve terminale
concordent. La protection MUST rester conservée. Une session de service sans
preuve de fin MUST rester non clôturable ; les tâches MUST rester non applicables.

#### Scenario: Import déjà clôturé
- **WHEN** le snapshot authentifié confirme la clôture du même RUN/SID/projet
- **THEN** CAB expose CLOSED et étape11 sans retirer IMPORT_PROTECTED ni modifier les reçus

#### Scenario: Service sans preuve terminale
- **WHEN** une session service UNKNOWN n'a ni tâches ni preuve de fin
- **THEN** CAB expose service et motif non clôturable sans inventer de tâche

### Requirement: Commande visuelle de réévaluation
L'interface MUST proposer une icône Réévaluer/clôturer avec diagnostic backend.
Une clôture normale admissible MUST être directe ; une régularisation historique
MUST exiger confirmation et justification. Chaque mutation MUST revérifier
preuves et autorité côté serveur, et conserver son reçu idempotent.

#### Scenario: Conditions modifiées après affichage
- **WHEN** une protection apparaît ou une preuve change avant le clic
- **THEN** la fermeture est refusée et le motif actualisé

### Requirement: Archivage des sessions validées
CAB MUST proposer un bouton d'archivage pour
les seules sessions CLOSED dont la clôture est prouvée. Une table dédiée MUST
conserver reçu et identité sans supprimer RUN, SID ni relations. Les sessions
archivées MUST quitter la liste courante et rester consultables dans l’onglet
Archivées de la page Sessions de leur projet.

#### Scenario: Session CLOSED validée archivée
- **WHEN** un utilisateur autorisé confirme l'archivage d'une session admissible
- **THEN** CAB conserve un reçu unique, préserve les liens et affiche la session dans l’onglet Archivées

#### Scenario: Session protégée non prouvée ou accès croisé
- **WHEN** une clôture n'est pas prouvée ou le projet n'est pas autorisé
- **THEN** CAB refuse l'archivage sans altérer les protections

### Requirement: Accueil et navigation du projet
Le clic sur un projet MUST ouvrir /projects/<ID>. Cette route MUST afficher
l'accueil. La maison avant Sessions MUST ouvrir cet accueil et porter un nom
accessible. Sessions MUST ouvrir /projects/<ID>/sessions. Incidents et
détails RUN MUST conserver leurs routes et protections.

#### Scenario: Sélection et navigation
- **WHEN** un utilisateur sélectionne un projet puis Sessions puis la maison
- **THEN** il voit successivement l'accueil, les sessions et le même accueil

### Requirement: Réconciliation d’archive dans un périmètre parent
CAB MUST accepter la réconciliation d’une archive dont le change et l’archive
sont déjà inclus dans un même répertoire parent du mandat, après les contrôles
d’identité, de preuve, d’absence d’effets en cours et de révision habituels.
Un périmètre étranger MUST rester refusé.

#### Scenario: Répertoire parent déjà cadré
- **WHEN** le mandat couvre le dossier parent du change et de son archive
- **THEN** CAB réconcilie le RUN sans élargir ni modifier les chemins cadrés

### Requirement: Rattachement natif d’un worktree Git
CAB MUST accepter une session native dont le répertoire est un worktree Git
enregistré du dépôt du projet, après vérification du dépôt commun et des racines.
Une identité différente, un autre dépôt ou un répertoire non enregistré MUST
rester refusé ; les contrôles de propriété et d’identité du journal sont conservés.

#### Scenario: Session dans un worktree du projet
- **WHEN** le répertoire natif est un worktree enregistré du dépôt du projet
- **THEN** CAB peut rattacher le journal à ce projet sans changer son identité

### Requirement: Bloc Git du projet
La page Forges du projet MUST afficher le bloc Git en premier, avant les cartes
de forges. Son titre MUST présenter le logo Git, le nom Git et un séparateur
vertical.

Le bloc Git MUST afficher après le courriel le nombre de commits accessibles depuis le commit courant. Ce nombre MUST être conservé dans PostgreSQL, recalculé en arrière-plan et diffusé via Electric lorsqu’il change. Un dépôt sans commit affiche zéro.

#### Scenario: Affichage du nombre de commits
- **WHEN** CAB mesure l’état Git d’un projet
- **THEN** le nombre de commits accessibles depuis le commit courant est enregistré et affiché dans le bloc Git.

#### Scenario: Affichage du bloc Git
- **WHEN** un utilisateur ouvre la page Forges d’un projet
- **THEN** il voit le bloc Git en premier, suivi des cartes des forges.

### Requirement: Version Git locale mutualisée
La version Git locale MUST être mutualisée en base et synchronisée via Electric,
puis affichée à côté du titre en plus petit. Elle MUST être vérifiée au maximum
une fois par 24 heures avec un décalage aléatoire mémorisé lors des redémarrages.

#### Scenario: Affichage de la version Git
- **WHEN** la version Git locale est connue
- **THEN** elle est affichée à côté du titre Git depuis la valeur mutualisée

### Requirement: Versions des forges mutualisées
Les versions Forgejo et GitLab et la dernière version disponible de l’API GitHub
MUST être mutualisées par instance et stockées en base. Les versions des forges
distantes MUST NOT être affichées dans les titres des blocs. Le résultat
d’authentification MUST porter le libellé « API ». Chaque version MUST être
vérifiée au maximum une fois par 24 heures avec un décalage aléatoire mémorisé.

#### Scenario: Version de forge connue
- **WHEN** une version de forge distante est connue
- **THEN** sa valeur reste conservée en base sans être affichée dans le titre

### Requirement: Configuration Git du projet
Le bloc Git MUST afficher sur deux colonnes les valeurs présentes de
GIT_USER_NAME, GIT_USER_EMAIL et LOCAL_DEFAULT_BRANCH avec des libellés lisibles.
Ces valeurs MUST suivre la projection PostgreSQL et Electric depuis project.env.
Un bouton MUST permettre de modifier ces trois valeurs dans project.env avec le
contrôle de révision existant, sans modifier les autres variables.

#### Scenario: Modification de la configuration Git
- **WHEN** un administrateur édite les valeurs Git du projet
- **THEN** seules les trois variables demandées peuvent être modifiées

### Requirement: Initialisation Git du projet
L’état Git MUST être conservé dans les données du projet et projeté via Electric :
1 si le dépôt est initialisé, 0 si `.git` est absent ou si son répertoire est
confirmé vide. CAB MUST réconcilier cet état lors des rafraîchissements Git, y
compris en arrière-plan. Un bouton MUST permettre l’initialisation uniquement
lorsque l’état conservé vaut 0. CAB MUST vérifier à nouveau l’état du disque
avant d’initialiser et MUST conserver la dernière valeur connue si l’état réel
est indéterminé.

#### Scenario: Dépôt non initialisé
- **WHEN** l’état conservé vaut 0
- **THEN** le bouton « Initialiser Git » est affiché dans le bloc Git.

#### Scenario: Purge laissant le répertoire Git vide
- **WHEN** un rafraîchissement constate qu’un répertoire `.git` est devenu vide
- **THEN** CAB publie l’état 0 et le bouton réapparaît sur la page Forges ouverte.
- **AND** si un administrateur clique sur le bouton et que `.git` est toujours vide, CAB initialise le dépôt, publie l’état 1 et retire le bouton.

#### Scenario: Dépôt Git invalide ou illisible
- **WHEN** Git ne reconnaît pas le dépôt et CAB ne peut pas établir que `.git` est absent ou vide
- **THEN** CAB conserve la dernière valeur connue et refuse l’initialisation.

### Requirement: État Git local du projet
À l’ouverture d’un projet, CAB MUST mesurer son état Git local en arrière-plan
et conserver une seule image par projet dans git_projects. La page MUST afficher
l’image enregistrée immédiatement puis recevoir les changements via Electric.
Une mesure indisponible MUST conserver la dernière image et signaler son
indisponibilité. Aucune analyse distante ni fetch ne sont réalisés.

#### Scenario: Mise à jour de l’état Git
- **WHEN** un projet est ouvert ou que le bouton de rafraîchissement Git est sélectionné et que l’état local diffère
- **THEN** CAB met à jour la même ligne et la page affiche la nouvelle image

### Requirement: Présentation de l’état Git local
Le bloc Git MUST présenter le dernier commit, son horodatage local au format
jj.mm.AA hh.mm, ses tags sous « Tag », l’état et les nombres de fichiers
suivis, modifiés, indexés, ignorés, non suivis et en conflit. Le bouton de
rafraîchissement MUST être animé pendant la mesure, à l’ouverture comme après
un clic.

#### Scenario: Affichage de l’état Git
- **WHEN** l’état Git est disponible
- **THEN** ses indicateurs sont affichés dans le bloc Git du projet

### Requirement: Stockage des objets Git
Le bloc Git MUST afficher les nombres et tailles des objets libres et compactés, le nombre de packs, les objets libres déjà compactés et les fichiers inutiles. CAB MUST mesurer ces indicateurs avec l’état Git, les conserver en PostgreSQL et diffuser leurs changements par Electric.

#### Scenario: Réconciliation des objets Git
- **WHEN** la page Forges est chargée ou que l’état Git est rafraîchi automatiquement ou manuellement
- **THEN** CAB actualise les indicateurs et les diffuse si leurs valeurs changent.

### Requirement: Indexation des fichiers suivis modifiés
Le bloc Git MUST proposer sur la ligne « Modifiés » une action visible uniquement lorsque le compteur est supérieur à zéro. CAB MUST afficher avant confirmation la liste des fichiers suivis concernés, y compris les suppressions suivies, sans inclure les fichiers non suivis. Après confirmation, CAB MUST vérifier que l’état observé n’a pas changé, indexer uniquement les fichiers listés et actualiser l’état Git diffusé via PostgreSQL et Electric. Tout résultat incertain MUST être signalé sans rejouer automatiquement l’opération.

#### Scenario: Examiner et indexer les fichiers modifiés
- **WHEN** l’utilisateur sélectionne l’action d’indexation des fichiers modifiés
- **THEN** CAB affiche la liste et attend une validation avant toute modification de l’index.

### Requirement: Commit local depuis le bloc Git
Un administrateur MUST pouvoir ouvrir une fenêtre de commit avec tag et description facultatifs. Le champ du tag MUST être vide par défaut et rester facultatif. CAB MUST indexer les modifications et créer le commit avec l’identité du projet et la description ou un message automatique. Il MUST créer le tag uniquement s’il est renseigné et diffuser l’état Git via PostgreSQL et Electric. Il MUST NOT lancer de push ou CI/CD.

#### Scenario: Suivi du commit
- **WHEN** un administrateur lance le commit depuis la fenêtre
- **THEN** la fenêtre se transforme en console et présente les étapes, les sorties réelles des commandes et le résultat en direct. Les étapes sont diffusées via PostgreSQL et Electric ; les sorties de console sont transmises à la session sans être stockées en base.

#### Scenario: Modifications disponibles
- **WHEN** un administrateur lance le commit et que des modifications sont indexées
- **THEN** CAB crée un commit local et réconcilie l’état Git.

#### Scenario: Tag existant
- **WHEN** le tag demandé existe déjà
- **THEN** CAB demande si le tag local doit être déplacé avant toute indexation.
- **AND** si le déplacement est confirmé, CAB protège la valeur observée du tag contre une modification concurrente et le déplace vers le nouveau commit.
- **AND** si le déplacement est refusé, CAB ne modifie pas le dépôt.

#### Scenario: Aucune modification
- **WHEN** aucune modification n’est à enregistrer
- **THEN** CAB ne crée pas de commit vide et réconcilie l’état Git.

### Requirement: Retrait du dernier commit local
Le bloc Git MUST proposer une corbeille pour le dernier commit. La fenêtre MUST permettre de retirer ce commit en conservant les modifications ou de revenir aux fichiers du premier parent. CAB MUST vérifier la référence observée avant de la déplacer et actualiser PostgreSQL et Electric. Les tags existants et les forges distantes MUST rester inchangés.

#### Scenario: Conserver les modifications
- **WHEN** l’administrateur choisit de conserver les modifications
- **THEN** CAB replace la branche sur le premier parent et conserve les fichiers et l’index.

#### Scenario: Revenir à l’état précédent
- **WHEN** l’administrateur choisit de supprimer les modifications du commit
- **THEN** CAB affiche une seconde fenêtre détaillant les fichiers à restaurer ou supprimer avant validation, y compris les fichiers présents dans les dossiers non suivis.
- **AND** après validation, CAB vérifie que la liste et la référence n’ont pas changé, replace la branche et les fichiers sur le premier parent, et supprime les modifications locales et les fichiers non suivis non ignorés.

#### Scenario: Référence modifiée ou résultat partiel
- **WHEN** le commit a changé depuis l’ouverture ou que la restauration des fichiers échoue après déplacement
- **THEN** CAB signale le résultat sans rejouer automatiquement l’opération.

### Requirement: Édition du tag Git local
Dans le bloc Git, chaque tag du dernier commit MUST ouvrir une fenêtre permettant de modifier son nom et sa description. CAB MUST vérifier que le tag et le commit observés n’ont pas changé, refuser un nom déjà utilisé et appliquer les changements localement sans publier vers les forges. Les changements MUST actualiser l’état PostgreSQL et Electric.

#### Scenario: Renommage ou description du tag
- **WHEN** un administrateur enregistre un tag valide dont la référence observée est inchangée
- **THEN** CAB conserve le commit ciblé et actualise le nom et la description du tag local.

#### Scenario: Nom du tag effacé
- **WHEN** un administrateur enregistre la fenêtre avec le champ Tag vide
- **THEN** CAB supprime uniquement le tag local, conserve le commit et actualise l’état Git.

#### Scenario: Ajout d’un tag absent
- **WHEN** le commit courant n’a pas de tag et qu’un administrateur sélectionne sa ligne Tag
- **THEN** CAB ouvre une fenêtre pour créer un tag local avec un nom et une description facultative, sans changer le commit.

#### Scenario: Corbeille du tag
- **WHEN** un administrateur sélectionne la corbeille associée à un tag local
- **THEN** CAB supprime ce tag sans confirmation supplémentaire, conserve le commit et actualise l’état Git.

#### Scenario: Modification concurrente
- **WHEN** le tag ou le commit a changé depuis l’ouverture de la fenêtre
- **THEN** CAB refuse la modification sans écraser la nouvelle référence.

### Requirement: Nettoyage des objets Git déjà compactés
Le bloc Git MUST proposer une action de nettoyage sur la ligne des objets à nettoyer uniquement lorsque leur nombre est supérieur à zéro. Cette action MUST supprimer seulement les objets libres déjà présents dans les packs, puis relire l’état Git et actualiser la projection PostgreSQL diffusée par Electric.

#### Scenario: Nettoyage demandé
- **WHEN** un administrateur sélectionne le nettoyage des objets déjà compactés
- **THEN** CAB exécute le nettoyage local et réconcilie l’état Git, ou signale son échec.

### Requirement: Consultation des modifications non indexées
Lorsque l’état Git affiche « Modifications », il MUST permettre d’ouvrir une
fenêtre en lecture seule présentant le résumé et la liste des modifications
non indexées du projet autorisé. Si aucune modification non indexée n’existe,
la fenêtre MUST le signaler.

#### Scenario: Détail des modifications
- **WHEN** un utilisateur sélectionne l’état « Modifications »
- **THEN** CAB affiche le résumé et la liste des fichiers non indexés

### Requirement: Consultation des compteurs Git
Les compteurs Suivis, Modifiés, Indexés, Ignorés, Non suivis et Conflits MUST
ouvrir une fenêtre en lecture seule listant les fichiers correspondants du projet
autorisé. Les listes volumineuses MUST être paginées et signaler toute troncature.

#### Scenario: Consultation d’un compteur
- **WHEN** un utilisateur sélectionne un compteur Git
- **THEN** CAB affiche les fichiers correspondants ou indique qu’il n’y en a aucun

### Requirement: Détail des changements indexés
Modifiés MUST réutiliser la fenêtre des modifications non indexées. Indexés MUST
afficher le résumé des changements indexés avant la liste des fichiers.

#### Scenario: Consultation des fichiers indexés
- **WHEN** un utilisateur sélectionne le compteur Indexés
- **THEN** le résumé des changements précède la liste des fichiers

### Requirement: Recherche dans les compteurs Git
Chaque fenêtre de compteur MUST proposer une recherche filtrant immédiatement
les lignes affichées. Le champ MUST se placer au-dessus de Fermer, à droite de
la pagination si présente.

#### Scenario: Filtrage des fichiers
- **WHEN** un utilisateur saisit une recherche dans une fenêtre de compteur
- **THEN** seules les lignes correspondantes restent affichées

### Requirement: Consultation des branches Git
La valeur de branche dans le bloc Git MUST ouvrir une fenêtre en lecture seule
présentant les branches locales et les références distantes connues localement,
leur synchronisation et les dépôts distants configurés. La consultation MUST
fonctionner sans connexion réseau et masquer les identifiants sensibles dans
les adresses.

#### Scenario: Consultation des branches
- **WHEN** un utilisateur sélectionne la valeur de branche du projet
- **THEN** CAB affiche les branches et les informations locales des dépôts

### Requirement: Consultation de l’historique des commits locaux

CAB MUST afficher l’historique Git du projet autorisé à raison de 25 commits maximum par page, avec une ligne par commit. Chaque ligne MUST présenter l’identifiant court, la date, l’auteur, les tags éventuels et le message. L’historique MUST offrir un filtre sur les informations affichées et une fenêtre de détail pour les commits accessibles depuis la branche du projet.

#### Scenario: Ouvrir et parcourir l’historique

- **WHEN** un utilisateur sélectionne le nombre de commits dans le bloc Git
- **THEN** CAB affiche la première page et permet de naviguer entre les pages disponibles
- **AND** CAB affiche la page courante et le nombre total de pages, permet d’atteindre le dernier commit et conserve le point de départ de la consultation
- **AND** le filtre affine l’ensemble de l’historique à la saisie et adapte la pagination
- **AND** l’identifiant ouvre le détail par-dessus l’historique du projet autorisé

### Requirement: Retrait de commits sélectionnés dans l’historique
L’historique Git MUST permettre de sélectionner un ou plusieurs commits, à l’exception du commit HEAD, et de demander leur retrait de la branche locale. Une case « Tout cocher » MUST sélectionner ou désélectionner les commits de la page affichée, sauf HEAD, sans modifier les sélections des autres pages. CAB MUST conserver l’arbre et les modifications locales, vérifier que HEAD n’a pas changé et ne pas déplacer les tags ni les autres branches. Les commits descendants réécrits changent d’identifiant ; CAB MUST en avertir l’utilisateur. CAB MUST refuser la réécriture de commits signés qu’il ne peut préserver.

#### Scenario: Demander la suppression sans sélection
- **WHEN** l’utilisateur demande la suppression sans commit coché
- **THEN** CAB l’invite à sélectionner au moins un commit.

#### Scenario: Confirmer la suppression de commits
- **WHEN** l’utilisateur demande la suppression avec des commits cochés
- **THEN** CAB présente une fenêtre de confirmation indiquant que les fichiers et modifications restent conservés et précisant l’effet sur les identifiants et les tags.

### Requirement: Consultation du dernier commit
L’identifiant du dernier commit dans le bloc Git MUST ouvrir une fenêtre de
consultation en lecture seule présentant son identifiant complet, son auteur,
sa date locale, ses références locales et le résumé des fichiers modifiés.
Le détail MUST être limité au dernier commit connu et aux projets autorisés.

#### Scenario: Ouverture du détail
- **WHEN** un utilisateur sélectionne l’identifiant du dernier commit
- **THEN** la fenêtre affiche ses informations et le résumé de ses fichiers

### Requirement: Consultation du dernier commit distant
Le dernier commit affiché par chaque forge MUST ouvrir une fenêtre en lecture seule présentant les informations disponibles auprès de la forge, notamment son identifiant, son auteur, sa date, son message et, lorsque disponible, le résumé des fichiers modifiés. CAB MUST limiter la consultation au dernier commit observé et au projet autorisé, sans exposer le token.

#### Scenario: Ouverture du détail distant
- **WHEN** un utilisateur sélectionne le dernier commit d’une forge
- **THEN** CAB lit les informations de ce commit auprès de la forge et les affiche dans une fenêtre de consultation.

### Requirement: Métadonnées publiques du fichier projet
project.env à la racine canonique MUST être la source de vérité des métadonnées
publiques. CAB MUST mémoriser leur instantané dans projects. L’accueil MUST
afficher PROJECT_NAME en grand et gras et PROJECT_VERSION ; PROJECT_LANGUAGES et PROJECT_FRAMEWORKS sont présentés dans le bloc Configuration dans l’ordre de déclaration.

#### Scenario: Présentation
- **WHEN** un projet contient un nom, une version et plusieurs langages et frameworks
- **THEN** le nom et la version sont affichés en titre et les langages et frameworks dans Configuration

### Requirement: Cartes et suppression des métadonnées

La page Forges d’un projet prêt MUST afficher Git local, Forgejo, GitHub et GitLab, dans cet ordre, même lorsque les variables d’une forge sont absentes.
Les cartes Forgejo, GitHub et GitLab MUST afficher les variables publiques
présentes de leur famille REMOTE respective. Un fichier absent, ambigu ou
inaccessible MUST être signalé sans contenu brut. Les variables retirées
MUST disparaître de l'instantané.

#### Scenario: Accès au dépôt distant
- **WHEN** l’URL, l’utilisateur et le dépôt d’une forge sont configurés
- **THEN** le nom de la forge ouvre le dépôt à l’adresse construite à partir de ces trois valeurs.

#### Scenario: Token dans la configuration de forge
- **WHEN** une carte Forgejo, GitHub ou GitLab est affichée
- **THEN** aucune ligne Token n’est affichée dans la carte et le token reste disponible dans la configuration de la forge.

#### Scenario: Bloc de configuration du projet
- **WHEN** la fiche d’un projet est affichée
- **THEN** le bloc « Configuration » de l’accueil affiche ID, nom, langages, frameworks, publication et version depuis PostgreSQL, puis Electric.
- **AND** les langages reconnus sont représentés dans l’ordre de `PROJECT_LANGUAGES` par des logos liés à leur site officiel ; les valeurs non reconnues restent lisibles.
- **AND** CAB MUST représenter CSS par le logo de CSS Next lié à `https://www.w3.org/TR/css/` et HTML par le logo HTML5 du W3C lié à `https://html.spec.whatwg.org/`. Les liens MUST être accessibles au clavier et porter le nom du langage.
- **AND** les logos Debian et Docker sont affichés lorsque leur variable vaut « Yes » et renvoient vers leurs sites officiels.

#### Scenario: Chemin d’un projet initialisé
- **WHEN** un administrateur modifie le chemin d’un projet initialisé
- **THEN** CAB le conserve uniquement dans PostgreSQL, sans écrire de variable de chemin dans `project.env`, après vérification que le nouveau dossier contient un `project.env` de contenu identique.
- **AND** la clé interne et les relations sont conservées ; le bloc est actualisé par Electric et le changement est refusé si une opération est active.

#### Scenario: Édition de la configuration du projet
- **WHEN** un administrateur ouvre le stylo du bloc « Configuration »
- **THEN** il peut modifier les variables publiques du bloc dans `project.env` après une vérification réussie de la source ; CAB vérifie la révision et l’unicité de l’identifiant avant d’enregistrer et synchronise PostgreSQL puis Electric.
- **AND** un changement d’identifiant actualise l’adresse canonique sans modifier la clé interne du projet.

#### Scenario: Premier enregistrement de la configuration
- **WHEN** un administrateur ouvre l’éditeur du bloc « Configuration » d’un projet dont le fichier `project.env` est absent
- **THEN** CAB MUST ouvrir l’éditeur sans créer le fichier et MUST créer le fichier lors de l’enregistrement explicite des valeurs validées, sous le compte propriétaire du projet.
- **AND** la révision MUST distinguer le fichier absent d’un fichier vide ou apparu depuis l’ouverture. CAB MUST refuser une création concurrente sans écraser son contenu et MUST synchroniser les métadonnées après un enregistrement réussi.

#### Scenario: Métadonnées et cartes

- **WHEN** les variables d’une forge sont absentes ou insuffisantes pour identifier le dépôt distant
- **THEN** la carte reste visible avec l’état « Non configurée » et l’administrateur peut ouvrir l’éditeur existant.
- **AND** CAB ne lance aucune vérification distante depuis cette carte et ne présente ni action distante ni résultat distant périmé.

#### Scenario: Configuration puis retrait d’une forge

- **WHEN** les métadonnées publiques présentent une cible de dépôt valide
- **THEN** la carte présente le lien du dépôt, ses données et les actions dont les prérequis sont satisfaits.
- **AND** si la cible est retirée, la carte reste visible et revient à l’état « Non configurée ».

### Requirement: État des dépôts distants
Les blocs Forgejo, GitHub et GitLab MUST afficher le dernier commit de la branche distante, son horodatage, ses versions, le nombre de commits et la taille du dépôt lorsque la forge fournit ces informations. CAB MUST conserver la dernière observation en PostgreSQL et diffuser ses changements par Electric, sans exposer les tokens.

#### Scenario: Réconciliation des dépôts distants
- **WHEN** un utilisateur ouvre la page Forges d’un projet
- **THEN** CAB affiche les données enregistrées puis vérifie les dépôts configurés en arrière-plan si le délai minimal automatique est écoulé.

#### Scenario: Vérification quotidienne
- **WHEN** l’horaire quotidien aléatoire mémorisé pour une forge et un projet est atteint
- **THEN** CAB vérifie le dépôt en arrière-plan et programme la prochaine vérification 24 heures après, même si aucune page n’est ouverte.

#### Scenario: Mesure indisponible
- **WHEN** une forge ou une information est indisponible
- **THEN** CAB conserve les dernières données valides du même dépôt, signale l’indisponibilité et ne présente pas une valeur inconnue comme zéro.

#### Scenario: Tags du dernier commit sur les trois forges
- **WHEN** la lecture des tags du dépôt distant est complète
- **THEN** la ligne Tag présente les noms des tags qui pointent sur le dernier commit de la branche observée, y compris les tags annotés retournés par la forge.
- **AND** elle indique l’absence de tag si aucun ne pointe sur ce commit.

#### Scenario: Tags répartis sur plus de dix pages
- **WHEN** une forge fournit davantage de pages de tags que les dix premières
- **THEN** CAB poursuit la lecture dans une limite bornée et inclut les correspondances des pages suivantes.

#### Scenario: Lecture des tags non confirmée
- **WHEN** la lecture des tags échoue ou atteint sa limite sans confirmer la fin
- **THEN** la ligne Tag indique que la mesure est indisponible.
- **AND** la dernière liste valide reste visible si elle concerne le même commit.

### Requirement: Rafraîchissement manuel des forges

Chaque bloc de forge avec une cible de dépôt configurée MUST proposer un bouton de rafraîchissement manuel. Son icône MUST être animée pendant la vérification de cette forge, y compris lors de l’ouverture de la page et des vérifications automatiques. L’état de vérification MUST être diffusé aux pages ouvertes via PostgreSQL et Electric.

#### Scenario: Rafraîchissement demandé

- **WHEN** un utilisateur sélectionne le rafraîchissement d’une forge configurée
- **THEN** CAB vérifie son dépôt et son authentification en arrière-plan, actualise les données et arrête l’animation à la fin.

#### Scenario: Rafraîchissement GitLab et politique TLS

- **WHEN** CAB consulte le dépôt GitLab
- **THEN** CAB applique la politique TLS commune des connexions aux forges configurées.

#### Scenario: Échec d’un rafraîchissement manuel

- **WHEN** une tentative manuelle sur GitLab, GitHub ou Forgejo échoue
- **THEN** l’Overview ouvre une fenêtre avec les étapes et erreurs expurgées de cette tentative, sans nouvelle requête de rafraîchissement.
- **AND** les dernières données valides restent affichées et le diagnostic exclut les jetons, en-têtes, réponses et exceptions brutes.

#### Scenario: Rafraîchissement réussi ou automatique

- **WHEN** une tentative manuelle réussit ou que la vérification est automatique
- **THEN** l’Overview ne déclenche pas de fenêtre de diagnostic.

### Requirement: Intervalle automatique des forges
CAB MUST limiter les vérifications automatiques de chaque forge et projet à une par intervalle minimal, réglable dans Administration / Git en minutes et conservé en PostgreSQL. Le défaut MUST être 60 minutes. Une vérification manuelle MUST rester possible sans attendre cet intervalle. La vérification quotidienne existante demeure active sous cette limite.

#### Scenario: Page ouverte plusieurs fois
- **WHEN** la page Forges est rouverte avant l’expiration de l’intervalle configuré
- **THEN** CAB affiche les valeurs mémorisées sans relancer la vérification automatique.

### Requirement: Synchronisation de branche et des tags vers une forge
Chaque bloc de forge distante avec une cible de dépôt configurée MUST proposer une action « Synchroniser » après « Envoyer ». CAB MUST présenter un aperçu de la branche cible, des commits et des tags à créer, modifier ou supprimer avant confirmation. La branche distante configurée MUST être alignée sur HEAD local et les tags distants sur tous les tags locaux ; les tags distants absents localement MUST être supprimés, sans déplacer d’autres branches. Un renommage de tag se traduit par la suppression de son ancien nom et la création du nouveau.

#### Scenario: Examiner la synchronisation
- **WHEN** l’administrateur ouvre la synchronisation d’une forge
- **THEN** CAB affiche les différences de branche et de tags sans modifier la forge.

#### Scenario: Confirmer la synchronisation
- **WHEN** l’administrateur confirme un aperçu encore valide
- **THEN** CAB synchronise la branche et les tags dans une transaction atomique et vérifie le résultat distant.
- **AND** CAB MUST utiliser les identifiants de forge qu’il gère, vérifier les références et tags locaux et distants observés, protéger chaque mise à jour par une lease explicite et demander une transaction Git atomique. CAB MUST vérifier l’état distant après l’envoi et signaler un résultat incertain sans rejeu automatique si la confirmation échoue. Les modifications non commitées MUST rester locales.

### Requirement: Envoi manuel de branche vers les forges

CAB MUST afficher le bouton « Envoyer » après le rafraîchissement de chaque forge ayant une cible de dépôt configurée et utiliser ses identifiants chiffrés. L’aperçu MUST indiquer branche cible, commit et tags. CAB MUST envoyer atomiquement la branche et les tags du commit, avec protection et vérification des références distantes. CAB MUST préserver les objets des tags annotés et contrôler la valeur distante de chaque référence modifiée.

#### Scenario: Confirmation de l’envoi

- **WHEN** l’administrateur confirme un aperçu encore valide
- **THEN** CAB actualise la branche et aligne ses tags même si la branche est déjà à jour, puis vérifie les références distantes et actualise l’état de la forge.

#### Scenario: Tag distant divergent

- **WHEN** l’aperçu observe un tag homonyme sur un autre objet
- **THEN** CAB présente les deux valeurs et les aligne lors de la confirmation de l’envoi normal, sur Forgejo, GitHub et GitLab.

#### Scenario: Envoi répété avec des références identiques

- **WHEN** l’aperçu confirmé et la forge correspondent au commit et aux tags locaux
- **THEN** CAB confirme leur égalité et actualise la carte.

#### Scenario: Tag divergent ou aperçu périmé

- **WHEN** les références confirmées ont changé
- **THEN** CAB refuse l’envoi sans écraser le tag ni appliquer de changement partiel.

#### Scenario: Résultat incertain

- **WHEN** l’envoi est interrompu ou son résultat n’est pas confirmé
- **THEN** CAB signale le résultat incertain, interdit le rejeu automatique et réconcilie sur toutes les références du reçu.

### Requirement: Comparaison des forges avec Git local
Chaque bloc de forge MUST afficher après la branche un état comparant son commit observé au commit local courant. La comparaison MUST distinguer les commits d’avance et de retard de la forge, être mémorisée en PostgreSQL et diffusée via Electric, puis recalculée à chaque actualisation locale ou distante. CAB MUST afficher une indisponibilité si les commits nécessaires ne sont pas connus localement et MUST NOT effectuer de fetch implicite.

#### Scenario: Détail de la comparaison
- **WHEN** l’utilisateur sélectionne l’état d’une forge
- **THEN** CAB affiche les commits comparés, les nombres d’avance et de retard et les commits distincts disponibles localement.

### Requirement: Authentification des forges
À l’ouverture de la page Forges d’un projet, CAB MUST afficher l’état d’authentification mémorisé pour chaque forge ayant une cible de dépôt configurée puis, lorsque l’intervalle automatique est écoulé, vérifier en arrière-plan l’identité avec ses données stockées. Le résultat MUST être conservé dans PostgreSQL et transmis par Electric. Les secrets MUST rester absents de la projection publique.

#### Scenario: Diagnostic interactif
- **WHEN** un utilisateur sélectionne l’authentification d’une forge
- **THEN** CAB ouvre une console, lance la vérification et affiche ses étapes et son résultat en direct, avec possibilité de la relancer, sans exposer le token.

#### Scenario: Modification des identifiants
- **WHEN** le compte ou le token d’une forge change
- **THEN** CAB invalide l’ancien état, planifie automatiquement une nouvelle vérification et transmet son résultat par PostgreSQL et Electric, même si une vérification précédente est encore en cours.

#### Scenario: Utilisateur ou token absent
- **WHEN** l’utilisateur ou le token de la forge est absent ou vide
- **THEN** CAB ne lance pas de tentative d’authentification, conserve l’état indéterminé `null` dans PostgreSQL et affiche « ... » via Electric.

#### Scenario: Identité vérifiée ou refusée
- **WHEN** la forge confirme l’identité attendue ou refuse l’authentification
- **THEN** le bloc affiche respectivement une coche verte ou une croix rouge.

#### Scenario: Accès Forgejo par le dépôt
- **WHEN** le token ne permet pas la lecture du profil utilisateur Forgejo
- **THEN** CAB vérifie le dépôt configuré et ne confirme l’authentification que si la réponse démontre un accès supérieur à la réponse anonyme ; un dépôt public accessible sans distinction reste non vérifié.

#### Scenario: Token GitHub ou GitLab limité au dépôt
- **WHEN** l’API du profil ne peut pas confirmer le compte configuré
- **THEN** CAB vérifie l’accès Git HTTPS au dépôt et ne confirme l’authentification que si l’accès authentifié est distinct de l’accès anonyme ; un dépôt public sans distinction reste non vérifié.

#### Scenario: Vérification indéterminée
- **WHEN** la forge est indisponible, la portée du token insuffisante ou les identifiants non configurés
- **THEN** le bloc indique que l’état n’est pas vérifié sans conclure à un échec d’authentification.

### Requirement: Édition des forges et chiffrement TPM
Chaque carte de forge MUST proposer une édition administrateur de ses variables et de son token local, masqué par défaut et affichable par un bouton. Les fichiers MUST être surveillés ; PostgreSQL conserve le token chiffré par le TPM et Electric ne reçoit aucun token en clair. Le paquet Debian MUST dépendre de systemd fournissant systemd-creds.

#### Scenario: Enregistrement d’un token
- **WHEN** un administrateur modifie un token de forge
- **THEN** CAB écrit `config/<forge>.token` et `config/<forge>.username` avec le propriétaire de la forge, puis synchronise le token chiffré par le TPM dans PostgreSQL, sans l’écrire dans project.env.

#### Scenario: Fichier modifié ou TPM indisponible
- **WHEN** la configuration a changé depuis l’ouverture ou que le TPM est inaccessible
- **THEN** CAB refuse l’enregistrement plutôt que d’écraser la modification concurrente ou de substituer un chiffrement logiciel.

### Requirement: Lecture littérale sans effet
CAB MUST NOT exécuter project.env. Seule une édition administrateur explicite des variables du projet ou de la forge sélectionnée MAY modifier ce fichier ; les autres lignes MUST être conservées. La migration automatique de PROJECT_TYPE lors d’une lecture de métadonnées fait exception pour cette seule clé. Les clés dupliquées, expressions, liens et fichiers non réguliers MUST être refusés.

#### Scenario: Syntaxe active
- **WHEN** le fichier contient une substitution shell
- **THEN** elle est refusée et aucun effet n'est exécuté

### Requirement: Liste publique fermée
CAB MUST limiter la projection aux variables publiques validées de l’éditeur
de projet, aux réglages Git publics, à REMOTE_GITLAB_REGISTRY et aux
REMOTE_(FORGEJO|GITHUB|GITLAB) de suffixes BASE_URL, OWNER, REPOSITORY, NAME,
BRANCH. Les URL avec identifiants, requête ou fragment et les valeurs
incertaines MUST être exclues, ainsi que les secrets en clair. Seul un
administrateur MAY consulter les tokens sans cache.

#### Scenario: Secrets
- **WHEN** le fichier contient un jeton ou une URL authentifiée
- **THEN** ces données ne sont ni mémorisées ni projetées

### Requirement: Actualisation du projet sélectionné
La sélection MUST afficher immédiatement l'instantané de base puis provoquer
une relecture autorisée. Tant que l'accueil est affiché, une modification,
suppression ou substitution atomique externe du fichier MUST actualiser
l'instantané et l'affichage via Electric sans rechargement de page. Les
abonnements MUST être libérés à la sortie. Les shapes MUST être limitées
au projet autorisé et à ses colonnes publiques, sans configuration privée.

#### Scenario: Modification externe et reconnexion
- **WHEN** project.env change pendant l'affichage, puis Electric se reconnecte
- **THEN** les dernières valeurs autorisées sont visibles sans double effet

#### Scenario: Isolation
- **WHEN** un utilisateur demande la shape ou le rafraîchissement d'un projet étranger
- **THEN** l'accès est refusé sans aucune donnée du projet

### Requirement: Cohérence des versions avant préparation du paquet
La préparation MUST valider la version du moteur contre les manifestes
CAB/CCAB/CABU, leurs commandes et les métadonnées frontend et Python.
Elle MUST refuser une divergence ou un fichier requis manquant avant toute
écriture du payload. La finalisation installée MUST conserver son refus
indépendant des versions divergentes.

#### Scenario: Plugin périmé
- **WHEN** un manifeste embarqué annonce une autre version que le moteur
- **THEN** la préparation échoue avant copie ou archivage et conserve le payload précédent

#### Scenario: Versions alignées
- **WHEN** moteur, commandes, manifestes et métadonnées partagent la version3.2.1
- **THEN** la préparation conserve cette version dans le manifeste runtime et la finalisation peut vérifier les mêmes contenus

### Requirement: Demande MCP agnostique de mise à jour CAB
cab_update MUST accepter une demande explicite provenant d’un acteur CAB actif
authentifié, indépendamment du compte, UID ou agent. Le request_id MUST être
durable et idempotent. Seules une version SemVer optionnelle et la source
officielle CAB MUST être admises ; aucun shell, URL ou paquet local du client.
Une demande concurrente MUST être refusée et une demande divergente MUST NOT
réutiliser le même identifiant. Le demandeur MUST être audité.

#### Scenario: Demande CABU
- **WHEN** un client CAB authentifié invoque CABU via le MCP
- **THEN** CAB enregistre le job sans sudo client ni liste de comptes imposée

#### Scenario: Réponse perdue
- **WHEN** le client relit ou répète la même demande
- **THEN** il obtient le même job sans réinstaller ni créer un deuxième effet

### Requirement: Installation autonome hors du service actualisé
CAB MUST exécuter le téléchargement officiel, le contrôle SHA256 et Debian,
l’installation et les vérifications via une unité système distincte de
cab.service. Ce parcours MUST survivre au redémarrage de CAB sans intervention
LLM. Les étapes et reçus MUST être durables. Un effet non réconcilié MUST
rester UNKNOWN et protégé contre tout rejeu automatique.

#### Scenario: Redémarrage pendant installation
- **WHEN** le paquet redémarre cab.service
- **THEN** le worker indépendant continue et le client MCP reprend la lecture du même job

### Requirement: Résultat OK uniquement après activation vérifiée
Le MCP MUST retourner state=OK et la version nouvelle uniquement après
confirmation du paquet entièrement configuré, du service READY à cette version
et de la finalisation vérifiée. Un échec MUST être explicite sans prétendre
à une réussite. Les gardes de maintenance existantes MUST rester applicables.

#### Scenario: Installation partielle
- **WHEN** postinst échoue ou le service n’atteint pas la version cible
- **THEN** la demande n’annonce pas OK et conserve son diagnostic et ses preuves

### Requirement: Disponibilité GitHub vérifiée en arrière-plan
Le chargement de l’accueil CAB MUST demander une vérification asynchrone de
la release GitHub officielle. CAB MUST partager un cache unique : une vérification faite depuis moins
de24heures MUST NOT être rejouée, même au chargement de l’accueil. Le prochain
contrôle automatique MUST être tiré au sort dans les24heures suivant
l’expiration de ce délai minimal. Les appels réseau MUST rester hors du rendu et des boucles métier.

#### Scenario: Accueil chargé pendant une réponse GitHub lente
- **WHEN** la vérification distante est en cours
- **THEN** CAB affiche immédiatement sa page et ses données disponibles et continue ses opérations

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

### Requirement: Page administrative de mise à jour manuelle
/administration/update MUST afficher la version locale et la version en ligne,
et fournir un bouton manuel permanent utilisant le job système commun. Chaque
ouverture authentifiée de cette page MUST demander un contrôle GitHub forcé,
hors de la limite du cache automatique24h, toujours sans bloquer le rendu.

#### Scenario: Consultation administrative
- **WHEN** l’administrateur ouvre la page de mise à jour
- **THEN** les versions connues et le bouton apparaissent immédiatement et le contrôle distant est demandé en arrière-plan

### Requirement: Contrat initial de finalisation autonome
CAB MUST conserver le cadrage métier immutable par RUN : nature, critères,
preuves attendues et décisions réservées. Les clients MUST pouvoir le déclarer
au cadrage. Une adoption explicite unique MAY être admise avant effet/revue/gel ;
les RUN anciens ou importés MUST NOT être migrés implicitement. Le seul argv
d'un contrôle récupérable MAY être révisé par son codeur propriétaire, directement
ou en piloté, sans validation intermédiaire, avec justification et empreinte attendue.

#### Scenario: Cadrage direct ou piloté
- **WHEN** un contrat couvre les critères avec checks ou preuves attendues
- **THEN** CAB le conserve et pilote sa finalisation sans soumission finale du codeur

#### Scenario: Validation pure du cadrage
- **WHEN** un agent consulte cab_contract ou finalization_validate avant admission
- **THEN** il reçoit les champs stricts, les natures et types de preuves, puis le contrat validé ou le code de refus, sans création de RUN ni effet

#### Scenario: Correction du contrat au prévol
- **WHEN** l'autorité corrige le contrat avant toute opération, preuve, modification de source, revue, gel ou import
- **THEN** finalization.configure accepte un contrat couvrant les mêmes critères, conserve l'ancien contrat et ses empreintes dans l'événement, et ne déclenche aucun travail

#### Scenario: Correction autonome d'un contrôle
- **WHEN** le propriétaire corrige un contrôle non exécuté, échoué ou périmé sans effet indécis, gel, import, revue ou clôture
- **THEN** CAB conserve ancien contrat et reçus, incrémente la révision du contrôle et exige une preuve nouvelle sans modifier les exigences métier

#### Scenario: Correction sous le bail du RUN
- **GIVEN** la tentative détient une réservation de ressource active et le premier contrôle est terminé en échec
- **WHEN** le propriétaire corrige la commande et relance le contrôle dans la même tentative
- **THEN** CAB conserve le même bail pendant la révision et la relance, conserve le reçu initial et attend une preuve de la nouvelle révision

#### Scenario: Protection d’un effet indécis
- **WHEN** le RUN détient le bail et garde un effet non terminal ou indécis
- **THEN** CAB refuse la révision et préserve le bail et l’historique

#### Scenario: Requête concurrente ou retour à un ancien contrôle
- **WHEN** une révision vise une empreinte périmée ou réutilise un ancien argv
- **THEN** CAB refuse la concurrence périmée et ne réactive jamais un succès d'une révision antérieure ; un doublon identique conserve son reçu

### Requirement: Registre de preuves authentifiées agnostique
CAB MUST lier chaque preuve à son producteur authentifié, projet, RUN, change,
révision et artefact applicable. Seuls les exécuteurs CAB ou producteurs autorisés
MUST pouvoir fournir des attestations. Une déclaration de codeur ou un document
libre MUST NOT devenir un reçu de test. Aucun couplage métier DIU n'est REQUIRED.

#### Scenario: Reçu réel et doublon
- **WHEN** un reçu réel identique est observé plusieurs fois
- **THEN** une seule preuve est conservée ; même identité et contenu différent sont refusés

#### Scenario: Usurpation ou portée divergente
- **WHEN** un codeur soumet une preuve de producteur ou cible un autre RUN sans habilitation
- **THEN** CAB refuse sans créer ni modifier de reçu d'exécution

### Requirement: Finalisation mécanique et attentes explicites
CAB MUST assembler et vérifier les preuves au fil des événements et au redémarrage.
Le contrat satisfait MUST conduire à CLOSED11/11, périodes et statistiques finalisées,
sans commande finale du LLM. Les validations réservées MUST rester exigées.
Les preuves manquantes, échouées ou périmées MUST apparaître avec actions précises
et identités des contrôles ou requêtes concernés. CAB MUST NOT déduire un succès,
réexécuter un travail ni transformer un ancien journal en reçu d'exécution.

#### Scenario: Contrat satisfait sans soumission du LLM
- **WHEN** les checks cadrés sont réussis, les preuves attendues reçues et le change archivé
- **THEN** CAB ferme la période du seul RUN sur snapshot réel et émet un reçu unique de clôture

#### Scenario: Reprise ou protection
- **WHEN** le service redémarre, un effet est UNKNOWN ou une source a changé
- **THEN** CAB expose les actions nécessaires et reprend ses contrôles sans rejouer de travail ni lever de protection

#### Scenario: Contrat ou preuve manquante
- **WHEN** un RUN attend un contrat, une exécution, un producteur, une archive ou une revue
- **THEN** le statut indique la commande ou l'autorité requise et ses faits manquants, sans action implicite ni fermeture inventée

### Requirement: Preuves adaptées à la nature et à la portée
CAB MUST distinguer développement, livraison, activation et service. Une preuve
commune MAY être référencée par plusieurs RUN si son périmètre est explicitement
vérifié, sans duplication d'exécution ni de statistiques. Une fin de tour LLM
ou une inactivité MUST NOT prouver la fin d'une session.

#### Scenario: Activation sans nouvelle exécution de tests
- **WHEN** un RUN d'activation reçoit les preuves d'installation et disponibilité cadrées
- **THEN** CAB le finalise sans inventer de tests de développement

#### Scenario: Service sans preuve de fin
- **WHEN** aucune attestation terminale du service n'est disponible
- **THEN** sa finalisation reste en attente, sans tâche ou résultat supposé

### Requirement: Relais MCP rechargeable sans rejeu
CAB MUST fournir un relais stdio stable pour Codex/OpenCode, indépendant du
moteur remplaçable. Il MUST conserver les requêtes métier et serveur en vol,
attendre une frontière sûre et MUST NOT rejouer un appel après redémarrage.
Seul le handshake protocolaire MAY être réinitialisé.

#### Scenario: Requête métier active pendant installation
- **WHEN** la version change alors qu'une requête est encore en vol
- **THEN** CAB diffère le remplacement, conserve le canal et transmet le reçu unique

#### Scenario: Frontière sûre
- **WHEN** aucun appel métier ni demande serveur ne reste indécis
- **THEN** le relais recharge le moteur et notifie le changement de catalogue

### Requirement: Preuve de moteur et de catalogue
CAB MUST enregistrer identité de processus, UID/profil, génération et version
chargée. Une lecture tools/list achevée MUST prouver la version de catalogue.
Une notification seule MUST NOT valoir acquittement de rechargement client.

#### Scenario: Catalogue non relu
- **WHEN** le moteur est rechargé mais le client n'a pas relu son catalogue
- **THEN** le reçu expose l'attente, sans prétendre que les outils sont actualisés

### Requirement: CABU et attente durable de son initiateur
Le relais MUST pouvoir maintenir l'attente du même job CABU pendant son propre
rechargement, par lectures seulement après admission unique. Le reçu MUST
séparer installation vérifiée et reconnexion effective des connecteurs actifs.

#### Scenario: CABU invoqué par le connecteur à remplacer
- **WHEN** la nouvelle version est prête alors que cab_update attend son reçu
- **THEN** le relais recharge son moteur sans réadmettre le job ni perdre sa réponse

### Requirement: Compatibilité et protections des anciens connecteurs
CAB MUST détecter les anciens connecteurs et signaler RELOAD_REQUIRED si aucune reprise sûre n'est disponible. Une reprise contrôlée du client MAY utiliser l’autorité bornée de sa demande CABU vérifiée, sans confirmation supplémentaire, avec identité kernel, quiescence, PIDFD et reçu durable. CAB MUST NOT arrêter arbitrairement un client ni injecter des requêtes dans son canal privé. SID/RUN, générations, secrets et reçus MUST rester conservés.

#### Scenario: Ancien connecteur sans interface de rechargement
- **WHEN** un processus déjà chargé n'a ni relais ni interface native accessible
- **THEN** CAB expose la reprise contrôlée nécessaire et son autorité, sans prétendre que son exécution ou sa reconnexion sont prouvées

#### Scenario: Dernier compteur d’un relais dont la sortie est prouvée
- **WHEN** les PIDFD confirment l’arrêt du relais et du moteur de l’instance visée et que le dernier heartbeat est au-delà du délai de récupération
- **AND WHEN** aucun effet non résolu, bail ni signalement explicite d’incertitude ne protège l’instance
- **THEN** CAB peut poursuivre la reprise en conservant au reçu le compteur, les identités et l’absence de résultat confirmé
- **AND THEN** CAB ne réémet pas l’appel et confirme la reconnexion uniquement sur un nouveau heartbeat et le catalogue attendu

#### Scenario: Le backend du relais descend d’un sous-processus de Codex
- **WHEN** le backend de remplacement est rattaché à un sous-processus direct de l’instance graphique vérifiée
- **THEN** CAB peut confirmer cette filiation si le sous-processus est du même UID, utilise le même exécutable de confiance et conserve la même identité noyau
- **AND THEN** CAB attend le heartbeat et le catalogue du relais avant de confirmer la reprise

### Requirement: Actualisation native du catalogue Codex
L'intégration CAB MAY activer mcp_tool_list_changed via la CLI native si elle
est disponible et sans choix explicite existant. Elle MUST préserver une
désactivation explicite, les autres configurations et les secrets. Une capacité
absente MUST rester diagnostiquée, sans déclaration de catalogue rechargé.

#### Scenario: Option disponible sans choix utilisateur
- **WHEN** la CLI native annonce cette option et aucun override n'existe
- **THEN** CAB l'active par cette CLI et vérifie sa valeur

#### Scenario: Désactivation explicite
- **WHEN** le profil déclare false
- **THEN** CAB conserve cette décision et expose la limite de reconnexion

### Requirement: Arrêt MCP borné à frontière sûre
CAB MUST arrêter seulement son moteur MCP enfant identifié par UID/PPID,
boot/start et pidfd. Il MUST vérifier la quiescence avant toute action et tout
signal. Arrêt gracieux puis SIGTERM MAY précéder SIGKILL si autorisé. Une
requête en vol/indécise, un PID divergent ou une sortie non prouvée MUST protéger
le processus ; aucune application native ni appel métier MUST être rejoué.

#### Scenario: Moteur ignorant SIGTERM
- **WHEN** le moteur reste vivant après les délais et la frontière reste sûre
- **THEN** CAB utilise SIGKILL par pidfd si autorisé puis vérifie sa sortie avant remplacement

#### Scenario: Protection ou désactivation
- **WHEN** un appel est indécis, l'identité diverge ou SIGKILL est désactivé
- **THEN** CAB refuse l'escalade correspondante et conserve un diagnostic

### Requirement: Politique et journalisation d'arrêt
CAB MUST valider mcp_reload dans /etc/cab/cab.json : graceful_timeout_seconds,
term_timeout_seconds et kill_timeout_seconds bornés0.1–120s, allow_sigkill booléen.
Il MUST fournir les seuls paramètres utiles au relais et enregistrer les étapes
techniques sans secrets ni contenu métier. Une politique indisponible MUST NOT
permettre SIGKILL. Un ancien relais MUST NOT être déclaré porteur du nouveau code.

#### Scenario: Politique modifiée
- **WHEN** l'administrateur enregistre une politique valide
- **THEN** les relais compatibles la lisent au prochain arrêt sans accès au fichier privé

### Requirement: Versions MCP observées diffusées en direct
CAB MUST exposer une projection autorisée minimale des connecteurs réellement
connectés, versions moteur/catalogue/relais et profil. Electric MUST pousser les
changements et déconnexions observés sans rafraîchissement de page. Aucun PID,
secret ni chemin privé MUST être exposé par ce flux.

#### Scenario: Changement ou déconnexion
- **WHEN** une nouvelle version ou une déconnexion est observée
- **THEN** Agents et le bandeau sont actualisés sur le même abonnement Electric

### Requirement: Libellés de versions avec indicateur connecté
Le bandeau MUST afficher à gauche d'API les groupes de connecteurs connectés,
avec boule verte et texte vert gras MCP Codex/OpenCode vX.Y.Z. Agents MUST afficher
les versions du même profil. Les versions différentes d'un profil MUST rester
visibles et un catalogue ancien MUST NOT être présenté comme actualisé.

#### Scenario: Plusieurs profils et versions
- **WHEN** Codex et OpenCode sont connectés avec plusieurs versions
- **THEN** les libellés sont groupés depuis API vers la gauche et les deux pages suivent les mutations sans reload

### Requirement: Accès effectifs sans politique de modes POSIX

Pour ses profils, états, preuves et ressources internes, CAB MUST utiliser
l’accès effectif accordé par l’OS. CAB MUST NOT refuser ces ressources selon
les bits POSIX ni normaliser leurs modes existants. L’authentification,
les identités de processus, l’intégrité des objets et les refus réels
d’accès MUST rester contrôlés sans exposer de credentials.

#### Scenario: Profil lisible aux droits hétérogènes

- **WHEN** le compte effectif peut lire son profil CAB régulier en 0770 ou autre mode
- **THEN** CAB MUST le charger sans chmod et utiliser son authentification normale

### Requirement: Surveillance permanente des connecteurs MCP CAB
Le service CAB MUST surveiller en permanence les connecteurs CAB des agents OpenCode, Codex et Codex CLI, indépendamment des pages ouvertes. Une reprise automatique MUST cibler une instance identifiée, préserver les opérations actives et conserver un reçu durable ; un résultat incertain MUST NOT être rejoué automatiquement.

#### Scenario: Relais OpenCode disparu
- **WHEN** OpenCode V2 indique le connecteur CAB connecté mais que son relais est absent et que l’instance et la frontière sûre sont vérifiées
- **THEN** CAB demande une reconnexion ciblée et confirme la reprise uniquement après réception d’un nouveau heartbeat.

#### Scenario: Connecteur Codex ou Codex CLI disparu
- **WHEN** un relais CAB est absent et que son contrôle natif est identifié et utilisable
- **THEN** CAB planifie une reprise par le contrôle natif existant, sous les mêmes protections d’opérations actives et de non-rejeu.

#### Scenario: Instance non identifiée ou effet incertain
- **WHEN** l’instance ne peut être identifiée, qu’une opération est active ou qu’une reprise est incertaine
- **THEN** CAB s’abstient de déclencher ou de rejouer la reconnexion.

### Requirement: API native prioritaire de rechargement MCP
CAB MUST privilégier l'API native de l'instance réelle de Codex, Codex CLI ou
OpenCode avant ses replis possédés. Un socket d'un autre app-server MUST NOT
attester la reprise d'un client existant. Chaque requête MUST garder son reçu ;
un effet indécis MUST interdire rejeu et escalade. La reprise MUST préserver
SID/RUN et exiger moteur et catalogue observés dans la version cible.

#### Scenario: API disponible
- **WHEN** l'instance autorisée expose une API native compatible à frontière sûre
- **THEN** CAB demande d'abord son rechargement puis observe le catalogue réel

#### Scenario: API absente ou effet indécis
- **WHEN** aucun point compatible n'est disponible ou son effet reste inconnu
- **THEN** CAB distingue indisponibilité et incertitude, conserve les preuves et ne rejoue aucune requête métier

### Requirement: Dépendance Debian inotify-tools
Le paquet Debian CAB MUST déclarer inotify-tools parmi ses dépendances.

#### Scenario: Construction du paquet Debian
- **WHEN** le paquet Debian CAB est construit
- **THEN** son champ Depends contient inotify-tools

### Requirement: Dépendance Debian Git
Le paquet Debian CAB MUST déclarer git parmi ses dépendances.

#### Scenario: Métadonnées du paquet
- **WHEN** la release Debian est construite
- **THEN** son champ Depends contient git

### Requirement: Profils et versions distincts des agents
CAB MUST distinguer le connecteur codex-cli de codex et leurs profils par compte.
Il MUST chercher la dernière version CLI sur les releases GitHub stables officielles,
et celle de Codex Desktop dans le dépôt APT ChatGPT, indépendamment du SDK embarqué.
Les caches MUST être distincts et vérifiés quotidiennement à instant aléatoire.
La configuration optionnelle codex_desktop_release_url MUST être une URL HTTPS sans credentials.

#### Scenario: Root CLI et Desktop ade
- **WHEN** les deux programmes sont présents sous des comptes différents
- **THEN** leurs commandes, profils, connexions et fournisseurs de version restent distincts

### Requirement: Première adoption native explicite
CAB MUST préparer les endpoints sous le compte effectif, sans déclarer raccordé
un frontend qui tourne encore en stdio. Le lanceur Codex MUST permettre son
raccordement au daemon fournisseur et la CLI MUST conserver le SID lors de resume.

#### Scenario: Client ancien sans socket
- **WHEN** son daemon est préparé mais son frontend n'est pas encore raccordé
- **THEN** CAB expose adoption_required et attend une vraie liaison IPC sans inventer de preuve

### Requirement: Finalisation du profil Codex CLI dédié
La validation du plan CABU MUST accepter codex-cli au même titre que codex et
opencode. Elle MUST conserver le compte et le profil dédiés du connecteur CLI.

#### Scenario: Profil CLI enrôlé
- **WHEN** un acteur codex-cli valide possède son profil local authentifié
- **THEN** cab finalize installe et vérifie ses intégrations au lieu de refuser son plan

### Requirement: Version corrective après échec CABU
finalization.retarget_release MUST permettre à l'autorité ou à l'admin local de
cibler le patch immédiatement suivant après CABU FAILED. La transition MUST être
idempotente et tracée, sans installation. Elle MUST conserver critères métier,
contrôles, producteurs et revue, ainsi que mandat, contrat et échec initiaux.
Seule la version littérale change ; une nouvelle preuve MUST être exigée.

#### Scenario: Patch correctif validé
- **WHEN** une livraison FAILED non encore prouvée est suivie d'une version corrective autorisée, avec empreinte courante, justification, nouvel identifiant CABU et sans effet, bail, gel, import ou revue
- **THEN** le même SID/RUN conserve son historique et attend le nouveau CABU sans rejouer l'ancien

#### Scenario: Effet indécis ou saut de version
- **WHEN** le CABU précédent est UNKNOWN ou la cible dépasse le patch immédiatement suivant
- **THEN** CAB refuse la transition et conserve toutes les protections

### Requirement: Catalogue et navigation des agents
La page /agents MUST alimenter les fiches et le menu latéral avec les agents déclarés dans la table PostgreSQL `agents`. Leur présentation suit l’exigence « Apparence de l’accueil Agents ». Les liens /agents/codex, /agents/codex-cli et /agents/opencode MUST afficher chacun la fiche correspondante sans recharger le document. Les états de processus, versions et connexions MUST rester issus des observations courantes et les secrets MUST NOT être stockés dans ce catalogue.

#### Scenario: Accueil des agents
- **WHEN** la page `/agents` est ouverte
- **THEN** les trois entrées du catalogue sont disponibles dans le menu et leurs états observés alimentent les cartes prévues par l’exigence « Apparence de l’accueil Agents ».

#### Scenario: Sélection d'un agent
- **WHEN** un administrateur sélectionne un agent dans la colonne
- **THEN** sa fiche, son nom comme titre principal et une barre de navigation avec un lien vers /agents sont affichés ; les autres agents restent accessibles dans le menu.

#### Scenario: Organisation d'une fiche agent
- **WHEN** une fiche agent est ouverte
- **THEN** les informations générales, les utilisateurs liés, les configurations MCP, la configuration générale et la configuration des plugins sont présentés dans cinq blocs distincts, adaptés à la largeur disponible.

### Requirement: Utilisateurs déclarés par agent
CAB MUST permettre à un administrateur de déclarer un compte présent dans `/etc/passwd` et doté d'un répertoire personnel existant. L'association à l'agent MUST être conservée dans `agent_users` et affichée par ordre alphabétique avec le chemin de configuration lorsqu'il existe, ou « Configuration non présente » sinon. Le retrait MUST supprimer seulement l'association. Cette opération MUST NOT modifier le compte système ni configurer le MCP.

#### Scenario: Compte et Home valides
- **WHEN** un administrateur déclare un compte local dont la Home existe
- **THEN** CAB l'associe à l'agent sans créer de doublon et affiche son identifiant et l'état de son fichier de configuration.

#### Scenario: Compte ou Home absent
- **WHEN** le compte est inexistant ou sa Home absente
- **THEN** CAB affiche respectivement « Compte inexistant » ou « Home inexistante pour le compte <USER> », sans créer d'association.

#### Scenario: Retrait d'un utilisateur
- **WHEN** l'administrateur utilise la corbeille d'un utilisateur
- **THEN** seule l'association affichée à cet agent est retirée de `agent_users`.

### Requirement: Réconciliation MCP des utilisateurs déclarés
La fiche MUST afficher les configurations des utilisateurs associés depuis PostgreSQL puis Electric. À chaque ouverture et tant que la fiche reste ouverte, CAB MUST réconcilier périodiquement leurs déclarations MCP en arrière-plan selon les scénarios ci-dessous. Un conflit ou un effet incertain MUST être signalé sans écrasement ni rejeu automatique. Le bloc MCP MUST afficher l’état de chaque utilisateur.

#### Scenario: État MCP par utilisateur
- **WHEN** un utilisateur est associé à l’agent
- **THEN** sa ligne affiche « OK · MCP cab · Déclaré » si la déclaration est vérifiée, « NOK · MCP cab · Non Déclaré » si elle est absente, ou « NOK · MCP cab · À vérifier » si son état est inconnu.

#### Scenario: Fichier Codex présent
- **WHEN** le fichier `.codex/config.toml` d'un utilisateur déclaré est présent et compatible
- **THEN** CAB assure de façon idempotente l'entrée MCP `cab`, affiche le chemin et indique « Déclaré ».

#### Scenario: Compte partagé entre Codex et Codex CLI
- **WHEN** le même compte est déclaré pour Codex et Codex CLI
- **THEN** l'entrée `cab` commune cible Codex en priorité.

#### Scenario: Fichier OpenCode présent ou absent
- **WHEN** un utilisateur déclaré dispose de `.config/opencode/opencode.json` ou `.config/opencode/opencode.jsonc`
- **THEN** CAB réconcilie leur contenu dans `opencode.jsonc`, conserve les valeurs non conflictuelles, privilégie celles du JSONC en cas de conflit, sauvegarde les fichiers initiaux puis retire le JSON après écriture vérifiée ; il assure la déclaration `mcp.servers.cab` compatible OpenCode V2.
- **WHEN** aucun de ces fichiers n'existe
- **THEN** CAB crée `.config/opencode/opencode.jsonc` dans la Home du compte avec le schéma OpenCode, les valeurs par défaut natives et la déclaration MCP CAB V2, puis affiche le chemin et l'état depuis PostgreSQL via Electric.
- **AND** les commentaires et les virgules finales d'un fichier JSONC existant sont conservés.
- **AND** CAB vérifie ou crée un profil d’authentification OpenCode propre au compte, sans écraser un profil existant ni renouveler un secret ; un conflit ou un résultat incertain est signalé.

#### Scenario: Aucun utilisateur déclaré
- **WHEN** aucun compte n'est associé à l'agent
- **THEN** le bloc Configuration MCP n'affiche aucun profil.

### Requirement: Consultation locale de la configuration d'un agent
Un administrateur MUST pouvoir ouvrir en lecture seule le fichier de configuration associé à un utilisateur déclaré. Sur demande explicite, la fenêtre MUST afficher le contenu complet directement au navigateur, sans journalisation ni mise en cache. CAB MUST contrôler l'identité du compte, le propriétaire et le type du fichier, refuser les liens symboliques et limiter la taille lue.

#### Scenario: Consultation autorisée
- **WHEN** l'administrateur sélectionne le chemin d'un fichier accessible et sûr
- **THEN** une fenêtre affiche son contenu complet en lecture seule, sans modifier le fichier.

#### Scenario: Accès non autorisé ou fichier non sûr
- **WHEN** le demandeur n'est pas administrateur ou que le fichier ne satisfait pas les contrôles de sécurité
- **THEN** CAB refuse la lecture et n'affiche pas le contenu.

### Requirement: Version CAB issue de la configuration
La version déclarée dans `/etc/cab/cab.json` MUST être conservée dans l'entrée `cab` de la table PostgreSQL `configuration`. CAB MUST surveiller le fichier et actualiser cette entrée et une projection Electric limitée à la version. Le bandeau et la version locale de la page de mise à jour MUST afficher la valeur enregistrée, puis les changements reçus par Electric. Une lecture invalide MUST préserver la dernière valeur valide ; la projection MUST NOT exposer d'autres données privées du fichier.

#### Scenario: Modification de la version déclarée
- **WHEN** le fichier contient une nouvelle version valide
- **THEN** l'entrée PostgreSQL, la projection Electric et l'affichage web sont actualisés sans rechargement de page.

#### Scenario: Configuration indisponible ou invalide
- **WHEN** le fichier ne peut pas être lu ou contient une version invalide
- **THEN** CAB conserve la dernière valeur valide et ne publie aucune valeur inventée.

#### Scenario: Base indisponible
- **WHEN** le catalogue ne peut pas être lu
- **THEN** l'interface signale l'indisponibilité sans inventer de données.

### Requirement: Statut courant des agents
La table `agents` MUST conserver l'installation, l'état du processus et la version locale observés, avec une valeur inconnue avant observation. CAB MUST actualiser ces valeurs en arrière-plan et les diffuser par Electric aux administrateurs. La fiche MUST afficher le dernier état enregistré dès son chargement, puis refléter les changements sans rechargement. Le titre MUST être vert et gras si l'agent est installé ; une pastille indique l'état du processus et la version locale suit le titre.

#### Scenario: Changement de processus
- **WHEN** l'observateur constate le démarrage ou l'arrêt d'un agent installé
- **THEN** PostgreSQL et la pastille de sa fiche sont actualisés par Electric.

#### Scenario: Première observation absente
- **WHEN** aucun état fiable n'a été observé
- **THEN** CAB conserve un état inconnu au lieu d'inventer une installation ou un arrêt.

### Requirement: Statut MCP mémorisé par agent
La table `agents` MUST conserver l'état MCP et les versions observées des connexions actives. CAB MUST actualiser ces données à partir des connexions authentifiées, les diffuser par Electric et afficher une pastille verte si au moins une connexion est active, rouge sinon. En l'absence d'observation, l'état MUST rester inconnu ; après déconnexion les dernières versions connues restent identifiées comme historiques.

#### Scenario: Connexion ou déconnexion MCP
- **WHEN** une connexion MCP authentifiée apparaît ou disparaît
- **THEN** l'état enregistré et la fiche correspondante sont actualisés sans rechargement ; plusieurs versions actives restent visibles.

#### Scenario: Binaire absent
- **WHEN** le binaire d'un agent est absent
- **THEN** sa fiche affiche la ligne « Binaire » avec « Non installé » à la place du chemin.

### Requirement: Vérification sur l'hôte autorisée par l'administrateur
Un administrateur local authentifié par le pair Unix root MUST pouvoir autoriser sur l'hôte un contrôle existant d'un RUN direct. CAB MUST vérifier la politique et la révision, exécuter les arguments exacts sous l'identité du propriétaire et conserver l'autorisation et un reçu `host-authorized`. Les contrôles ordinaires MUST rester isolés et les protections et reçus antérieurs MUST être préservés.

#### Scenario: Contrôle autorisé
- **WHEN** l'administrateur local autorise un contrôle existant et que sa politique reste courante
- **THEN** CAB l'exécute une seule fois sur l'hôte sous l'identité du propriétaire et conserve son reçu corrélé.

#### Scenario: Injection ou politique modifiée
- **WHEN** un codeur tente d'injecter l'autorisation ou que la politique a changé
- **THEN** CAB refuse l'exécution sur l'hôte.

### Requirement: Retrait observé des anciens services importés
CAB MUST pouvoir clôturer automatiquement un service interne CCAB ou SGS importé
lorsque son identité est prouvée par le snapshot intact, son acteur composant est
inactif, aucun effet, bail ou mesure n'est ouvert, aucun processus/unité historique
n'est actif et cab.service est READY. Il MUST conserver IMPORT_PROTECTED et
émettre un reçu du constat courant sans inventer de date historique de fin.

#### Scenario: Ancien composant remplacé
- **WHEN** toutes les preuves de retrait et de remplacement sont observées
- **THEN** CAB conserve l'import, passe le RUN en CLOSED11 et le rend archivable sans rejeu

#### Scenario: Service encore actif ou observation incomplète
- **WHEN** le composant fonctionne encore ou une preuve ne peut pas être vérifiée
- **THEN** CAB conserve le RUN et ses protections sans le clôturer

### Requirement: Suppression explicite d'une session CAB
CAB MUST proposer une corbeille à droite de la ligne et une prévisualisation de
suppression transactionnelle du RUN sélectionné et de ses données propres.
La confirmation irréversible et, en cas de transversalité, la confirmation des
liens partagés MUST être exigées. SID, change et import partagés MUST être
conservés. La suppression MUST refuser un effet, bail, reçu ou incident non résolu.
Les fichiers de la copie principale MUST NOT être supprimés et un reçu minimal MUST subsister.

#### Scenario: Session partagée
- **WHEN** le RUN partage son SID, son change, son import ou ses avis avec d'autres RUN
- **THEN** la fenêtre affiche les liens et exige une confirmation supplémentaire ; toute référence de coordination encore utilisée empêche la suppression

#### Scenario: Validation fraîche et suppression
- **WHEN** une session CLOSED prouvée est confirmée sur un aperçu courant
- **THEN** CAB supprime ses enregistrements propres atomiquement, conserve les ressources partagées et restitue le même reçu après une répétition de la même requête

#### Scenario: Copie Git privée admissible

- **GIVEN** la branche privée et son worktree enregistrés sont propres, intégrés à la branche principale et sans autre propriétaire
- **WHEN** la suppression du RUN est confirmée sur un aperçu courant
- **THEN** CAB MUST enregistrer la cible Git dans son reçu, retirer le dossier et son enregistrement Git puis supprimer cette seule référence privée.
- **AND** CAB MUST conserver le SID partagé, les autres RUNs et les preuves de livraison.

#### Scenario: Copie Git protégée ou changeant après l’aperçu

- **WHEN** la copie est modifiée, partagée, non intégrée ou son identité diverge
- **THEN** CAB MUST préserver la copie Git et exposer le motif sans effacer des données étrangères.

#### Scenario: Nettoyage interrompu

- **WHEN** l’enregistrement du RUN a été supprimé mais le nettoyage Git est interrompu
- **THEN** CAB MUST vérifier l’intention du reçu, les ressources effectivement absentes et le commit avant de poursuivre les seules étapes restantes.
- **AND** une demande identique MUST restituer le même résultat, et un identifiant utilisé pour une intention différente MUST être refusé.

### Requirement: Retrait administratif explicite d'une session technique importée
Sur décision explicite du développeur, un administrateur MUST pouvoir retirer
une session technique directe importée sans preuve de fin historique. CAB MUST
vérifier le snapshot, l'acteur inactif et l'absence d'opération, bail, mesure ou
session active liée. Le reçu MUST dater le constat actuel, conserver les limites
et IMPORT_PROTECTED, sans acceptation métier ni rejeu, puis autoriser l'archivage.

#### Scenario: Retrait technique autorisé
- **WHEN** la décision explicite, le motif et l'empreinte d'import concordent avec une session admissible
- **THEN** CAB enregistre le reçu et son audit, conserve SID et génération, clôture CLOSED11 et permet l'archivage sans exiger une archive métier inexistante

#### Scenario: Autorisation absente ou contexte protégé
- **WHEN** une autorisation manque ou un effet, acteur actif ou snapshot divergent empêche le retrait
- **THEN** CAB refuse sans modifier le RUN

### Requirement: Constat d'arrêt sans résultat d'un test local
CAB MUST réconcilier de façon autonome un test local sandbox UNKNOWN/ProcessLookupError
selon sa politique de service. Un administrateur MAY aussi demander ce constat
explicitement. CAB MUST vérifier l'intégrité
du reçu, le même atelier, l'absence observée de processus et de spool, et les
baux de fichiers du projet à la bonne génération. Le reçu UNKNOWN et son empreinte
MUST rester intacts ; un constat distinct MUST tracer l'arrêt sans résultat.

#### Scenario: Arrêt constaté et résultat indisponible
- **WHEN** les vérifications passent et le retrait du blocage est autorisé
- **THEN** l'état opérationnel devient CANCELLED, les seuls baux concernés sont libérés et l'audit conserve le reçu original sans déclarer de tests réussis ni rejouer la commande

#### Scenario: Atelier actif ou effet hors sandbox
- **WHEN** un processus utilise encore l'atelier, une observation manque ou le test était autorisé sur l'hôte hors sandbox
- **THEN** CAB refuse cette réconciliation bornée et conserve les protections

#### Scenario: Supervision autonome sans décision par opération
- **WHEN** un RUN actif non suspendu possède un cadrage résolu, un acteur actif et un test sandbox admissible dont l'arrêt est prouvé
- **THEN** le superviseur applique seul le constat avec authority=cab-policy, conserve le reçu et ne demande aucune validation humaine par opération

#### Scenario: Identité d'exécuteur encore vivante ou preuve incomplète
- **WHEN** le processus enregistré reste vivant, l'atelier ne peut pas être vérifié ou le test est externe ou autorisé sur l'hôte
- **THEN** CAB conserve UNKNOWN et ses baux ; le statut expose le motif de protection sans effet ni rejeu

### Requirement: Arrêt borné de l'exécuteur et conservation de sa sortie
L'exécuteur MUST borner la sortie capturée et l'attente. Il MUST envoyer au plus
une tentative d'arrêt au groupe vivant, tolérer sa disparition observée, garder
la sortie partielle et enregistrer l'identité du processus. Un arrêt non confirmé
MUST rester UNKNOWN ; une limite atteinte MUST NOT être assimilée à une réussite.

#### Scenario: Sortie dépassant la limite
- **WHEN** la capture atteint sa limite et le groupe se termine
- **THEN** CAB conserve la sortie bornée et le résultat natif sans renvoyer de signaux répétés à un groupe disparu

### Requirement: PostgreSQL multi-majeur
CAB MUST prendre en charge PostgreSQL 17 et 18. Son paquet MUST dépendre de
postgresql et postgresql-common. La référence de version et de cluster MUST
être persistée sous /etc/cab indépendamment de DIU. L'amorçage Web MUST choisir
la version supportée fournie par Debian sans créer de base avant validation.

#### Scenario: Installation Forky
- **WHEN** le premier parcours Web est validé sur une machine fournie en PG18
- **THEN** le cluster CAB utilise PG18 et sa référence est enregistrée

### Requirement: Migration majeure protégée
CAB MUST comparer au démarrage la référence, le serveur réel et la cible Debian.
Un écart MUST déclencher une qualification puis migration du seul cluster cab,
avec sauvegarde et reçu durable. CAB MUST vérifier l'intégrité avant adoption
et conserver l'ancien cluster, les SID/RUN et reçus, sans rejouer les opérations.

#### Scenario: Passage de PG17 à PG18
- **WHEN** la cible Debian installée devient PG18 et le cluster CAB est en PG17
- **THEN** CAB sauvegarde et migre à frontière sûre, vérifie les données et reprend Electric

#### Scenario: Migration interrompue
- **WHEN** CAB retrouve un reçu de migration non terminal après dispatch
- **THEN** les deux clusters et les preuves restent conservés et aucun effet n'est rejoué

### Requirement: Frontière et reprise PostgreSQL
Un effet indécis ou un client actif MUST interdire la bascule PostgreSQL.
Une migration interrompue MUST NOT être réémise automatiquement. Electric MUST
reconstruire son flux après une migration logique sans ancienne projection.

#### Scenario: Opération protégée
- **WHEN** une opération possède un reçu UNKNOWN non réconcilié
- **THEN** la migration est refusée et ce reçu demeure intact

### Requirement: Interface CAB adaptée aux écrans
L’interface CAB MUST adapter ses pages, sa navigation et ses fenêtres à la largeur disponible. La présentation existante en 3840 × 2160 MUST rester la référence sur grand écran. Les données, états et actions MUST rester accessibles.

#### Scenario: Grand écran de référence
- **WHEN** une page CAB est affichée en 3840 × 2160
- **THEN** elle conserve ses dispositions de référence et ses commandes.

#### Scenario: Détail d’un agent en 4K
- **WHEN** une page de détail d’agent est affichée en 3840 × 2160
- **THEN** ses blocs occupent toute la largeur disponible, avec au maximum quatre blocs de même largeur par ligne.

#### Scenario: Détail d’un agent en Full HD
- **WHEN** une page de détail d’agent est affichée avec une largeur disponible de 1920 pixels
- **THEN** quatre blocs restent sur la première ligne et la typographie varie progressivement avec la largeur jusqu’au référentiel 4K.

#### Scenario: Téléphone ou tablette
- **WHEN** la largeur disponible ne permet plus la présentation de référence
- **THEN** la navigation, les blocs et les fenêtres s’adaptent sans débordement horizontal de la page et les textes longs restent lisibles.

#### Scenario: Sessions sur écran contraint
- **WHEN** un tableau de sessions ou d’archives ne dispose pas de la largeur nécessaire
- **THEN** ses données et actions restent accessibles dans une présentation adaptée avec leurs libellés.

#### Scenario: Contenu et opérations préservés
- **WHEN** la présentation change selon la taille de l’écran
- **THEN** CAB conserve les mêmes données, les mises à jour en direct et les mêmes actions métier.

#### Scenario: Barres d’onglets sur plusieurs rangées
- **WHEN** les onglets d’un tableau, d’un lecteur ou d’une navigation dépassent la largeur disponible de leur panneau
- **THEN** les onglets passent à la ligne dans leur ordre initial, sur autant de rangées que nécessaire, sans défilement horizontal de la barre
- **AND** les onglets restent sélectionnables à la souris et au clavier, y compris sur les rangées suivantes

### Requirement: Attente du catalogue MCP sans rechargement répété
Lorsqu’un relais dispose déjà d’un moteur vivant à la version cible mais attend encore la lecture du catalogue par le client, CAB MUST conserver cet état d’attente sans redémarrer le moteur en boucle. La reconnexion et la mise à jour MUST rester en attente jusqu’à observation du catalogue réel ou d’un état terminal admissible.

#### Scenario: Catalogue encore non lu
- **WHEN** le moteur est chargé à la version cible et que le catalogue du client n’est pas encore observé
- **THEN** CAB attend le catalogue sans rejouer le rechargement ni déclarer le connecteur prêt.

#### Scenario: Déconnexion explicitement confirmée
- **WHEN** un administrateur confirme la déconnexion d’un relais ciblé après vérification de l’arrêt de ce relais et de son moteur, sans requête ni effet incertain à la dernière observation
- **THEN** CAB conserve un reçu de déconnexion explicite, sans déclarer le catalogue lu ni le relais reconnecté, et réévalue la mise à jour concernée.

#### Scenario: Relais de remplacement
- **WHEN** un relais ciblé disparaît mais que son client reste actif
- **THEN** CAB ne considère comme remplacement qu’un relais nouveau lié à la même instance ; un autre relais déjà présent ne constitue pas une preuve.

### Requirement: Réglages responsives partagés
CAB MUST fournir six profils de référence : mobile 390 px, tablette 768 px, HD 1366 px, Full HD 1920 px, QHD 2560 px et 4K 3840 px. Chaque profil MUST comporter deux multiplicateurs réglables de 50 à 150 %, l’un pour la taille générale de l’interface et l’autre pour les polices ; tous valent 100 % par défaut et conservent les comportements responsives existants. Entre deux références, les multiplicateurs MUST être interpolés linéairement et rester constants hors de la plage.

#### Scenario: Modification partagée entre pages
- **WHEN** un administrateur enregistre les pourcentages d’un profil
- **THEN** CAB les conserve en PostgreSQL et diffuse une projection limitée aux préférences d’interface via Electric ; les pages ouvertes les appliquent sans rechargement.

#### Scenario: Ancien client
- **WHEN** un client ancien enregistre le thème ou la police globale sans profils responsives
- **THEN** les profils préexistants sont conservés.

#### Scenario: Mode développeur
- **WHEN** un administrateur active le mode développeur depuis la page de mise à jour
- **THEN** CAB affiche dans le bandeau des pages ouvertes les commandes d’échelle de l’interface et des polices pour le profil de résolution le plus proche ; les modifications sont persistées et diffusées par Electric.
- **AND** la désactivation masque ces commandes sans modifier les réglages des profils.

### Requirement: Références responsives propres aux pages
CAB MUST conserver en base des références de taille d’interface et de police propres à chaque page et chaque profil de résolution. Une référence non renseignée vaut 100 %. Le changement d’une référence depuis le bandeau MUST affecter uniquement la page visée et être synchronisé par Electric avec les autres fenêtres de cette page.

#### Scenario: Multiplicateur global
- **WHEN** les pourcentages globaux sont modifiés dans l’administration
- **THEN** chaque page applique le produit de ses propres références et des facteurs globaux, sans effacer ses références.

#### Scenario: Mode développeur
- **WHEN** un administrateur active le mode développeur depuis la page de mise à jour
- **THEN** les commandes du bandeau modifient les références de la page courante pour le profil de résolution le plus proche.
- **AND** le mode développeur est désactivé par défaut sur une installation neuve.

### Requirement: Confirmation administrative d’une liaison MCP arrêtée
CAB MUST permettre à un administrateur de confirmer explicitement la déconnexion d’un relais ciblé par un reçu de mise à jour, uniquement après vérification de l’arrêt effectif du relais et de son moteur et de l’absence de requête ou d’effet incertain à la dernière observation et d’opération ou de bail actif pour son acteur. CAB MUST conserver la décision et ses identités dans le reçu et l’audit, sans la présenter comme une reconnexion ou une lecture de catalogue.

#### Scenario: Confirmation de la déconnexion
- **WHEN** la cible du reçu est arrêtée et que l’administrateur confirme sa déconnexion
- **THEN** CAB enregistre l’état DISCONNECTED et réévalue le même reçu sans lancer une nouvelle installation.

#### Scenario: Cible vivante ou effet incertain
- **WHEN** l’arrêt ne peut pas être prouvé ou qu’un effet reste incertain
- **THEN** CAB refuse la confirmation et conserve la protection de la mise à jour.

### Requirement: Surveillance récursive et limitation des analyses Git
CAB MUST surveiller récursivement les dossiers des projets enregistrés, adapter la surveillance aux ajouts, suppressions, renommages et déplacements de projet et regrouper les événements dans une file en mémoire par projet. Il MUST limiter à une analyse Git simultanée pour CAB et appliquer les délais configurés uniquement aux analyses automatiques. Un clic manuel MUST les ignorer. Une perte d’événements MUST déclencher une reconstruction de la surveillance et une réconciliation.

#### Scenario: Activité continue
- **WHEN** des fichiers changent sans interruption
- **THEN** CAB regroupe les événements et lance une analyse au plus tard après le délai maximal, sous réserve de l’intervalle minimal et de la disponibilité du worker

#### Scenario: Relance manuelle
- **WHEN** un utilisateur demande une relance manuelle
- **THEN** CAB ignore les délais automatiques tout en conservant une seule analyse simultanée

### Requirement: Réglages Git en base
Administration / Git MUST permettre de modifier les délais en secondes conservés dans PostgreSQL : calme, intervalle minimal et attente maximale. Les valeurs initiales MUST être 7, 30 et 70 et s’appliquer sans redémarrage.

#### Scenario: Modification des délais
- **WHEN** un administrateur enregistre des délais valides
- **THEN** CAB les conserve en base et les applique aux prochaines analyses

### Requirement: Navigation Forges d’un projet
Le menu des projets MUST présenter les entrées Archives, Forges, Incidents et Sessions par ordre alphabétique. La page `/projects/<identifiant>/forges` MUST afficher le nom et la version du projet à partir de ses métadonnées, avec actualisation via Electric.

#### Scenario: Ouverture de la page Forges
- **WHEN** un utilisateur ouvre Forges depuis un projet accessible
- **THEN** CAB affiche la page propre à ce projet avec son nom, sa version, le sous-titre « DEPÔTS DU PROJET », puis les blocs Git et forges.
- **AND** les lectures Git et les vérifications de forges déclenchées à l’ouverture sont effectuées depuis cette page plutôt que depuis l’accueil.

#### Scenario: Présentation commune des pages du projet
- **WHEN** un utilisateur ouvre Archives, Incidents ou Sessions
- **THEN** CAB présente le nom et la version du projet suivis du nom de la page, avec la même typographie et le même menu que Forges.

### Requirement: Instantané Git du change
CAB MUST enregistrer en PostgreSQL, avant le travail de codage d'un change, un instantané Git lié au projet et au change, comprenant HEAD, branche et états de l'arbre et de l'index sans contenu de fichier ni secret.

#### Scenario: Démarrage et reprise
- **WHEN** le change démarre puis qu'une session le reprend
- **THEN** CAB conserve l'instantané initial et rattache les observations de session sans le remplacer.

### Requirement: Index Git isolé par session

CAB MUST lier chaque connexion MCP à son RUN natif vérifié et refuser les opérations Git pour un autre RUN. CAB MUST réserver les fichiers avant modification, refuser les réservations concurrentes d’un même fichier physique, gérer un index isolé par session et refuser l’indexation lorsque l’attribution ou l’état est incertain.

#### Scenario: Réservation et restitution par profil

- **WHEN** une session écrit un fichier
- **THEN** le profil par tentative exige sa réservation à l’ouverture du passage qui l’écrit
- **AND** le profil historique conserve la restitution dès la fin de l’écriture

#### Scenario: Restitution d’une écriture avant qualification

- **WHEN** une écriture est terminée et le bail est restitué à la frontière de tentative ou selon le profil historique
- **THEN** CAB conserve son empreinte et exige pour l’indexation ultérieure la qualification de la révision, des octets identiques à la preuve et l’absence de réservation étrangère

#### Scenario: Tests et lectures des sources

- **WHEN** un agent lit des fichiers du projet, y compris lors d’un test local
- **THEN** il ne réserve aucun fichier pour ces lectures et lit l’arbre qualifié du RUN en lecture seule dans le sandbox, y compris le worktree du change si le profil en prévoit un
- **AND** les nouveaux fichiers de test restent sous /tmp ou dans le banc Debian 13 Docker ou LXC qualifié
- **AND** les fichiers de test restent exclus des réservations et de l’indexation CAB

#### Scenario: Échéance du verrou d’écriture

- **WHEN** un verrou d’écriture reste actif
- **THEN** CAB avertit le propriétaire une minute avant l’échéance de cinq minutes
- **AND** les restitutions suivent les règles d’avis du registre des réservations

#### Scenario: Deux sessions et fichier partagé

- **WHEN** deux sessions préparent des fichiers distincts ou revendiquent un même fichier
- **THEN** leurs index restent distincts et CAB refuse une attribution concurrente ambiguë dans une arborescence partagée
- **AND** les éditeurs extérieurs conservent les droits accordés par le système

#### Scenario: Archivage du change

- **WHEN** le change est archivé avant la fin de sa livraison
- **THEN** CAB conserve les index nécessaires et leurs preuves jusqu’au résultat confirmé

#### Scenario: Préservation des objets de session

- **WHEN** une étape validée est indexée
- **THEN** CAB protège l’arbre Git et son commit de base par des références internes non publiées jusqu’à la livraison confirmée et au retrait contrôlé de l’index

### Requirement: Livraison Git et CI/CD par CAB
Lorsque la CI/CD est autorisée, CAB MUST recevoir la version, mettre à jour `PROJECT_VERSION`, créer le commit et un tag égal à la version, puis envoyer la branche et ce tag aux forges configurées avec protection concurrente. Les opérations Git des sessions MUST passer par CAB.

#### Scenario: Livrer la version demandée
- **WHEN** une session autorisée demande CICD sur une version valide
- **THEN** CAB livre les fichiers préparés dans l’index du change et préserve les autres chemins

#### Scenario: Global CAB confirmé dans le commit
- **WHEN** le rapport global indexé correspond à une écriture CAB confirmée
- **THEN** CAB peut l’inclure après vérification de son entrée d’index

#### Scenario: CICDF sur le projet entier
- **WHEN** une session autorisée demande explicitement CICDF
- **THEN** CAB fige et livre les fichiers admissibles modifiés ou indexés du projet, y compris hors du change courant
- **AND THEN** CAB préserve les index isolés des autres sessions et refuse les conflits ou effets incertains
- **AND THEN** le reçu conserve le périmètre choisi sur cette version

### Requirement: Autorisation interprojets générique
CAB MUST vérifier une autorisation explicite liée à la session native, au projet cible et aux chemins concernés avant d'accepter un rattachement interprojets. Cette autorisation MUST être persistée et révocable, sans nom ou chemin de projet particulier codé dans CAB.

#### Scenario: Session autorisée pour un autre projet
- **WHEN** une session native vérifiée intervient sur un projet cible explicitement autorisé
- **THEN** CAB accepte uniquement les chemins autorisés et conserve l'identité native réelle.
- **AND** il refuse une autre cible ou un chemin hors autorisation.

### Requirement: Entrée CICD distribuée
CAB MUST distribuer les plugins CICD et CICDF, leurs skills et leurs commandes. CICD MUST transmettre la version avec le périmètre du change. CICDF MUST transmettre la version avec le périmètre complet sur mandat explicite. Les deux parcours MUST consulter le même reçu sans relancer un effet incertain.

#### Scenario: Parcours disponible ou connecteur ancien
- **WHEN** un connecteur propose le point d’entrée demandé
- **THEN** le skill utilise cet outil et consulte le reçu
- **AND THEN** si l’outil manque, le skill indique que le connecteur doit être rechargé

### Requirement: Indexation immédiate du rapport statistique global
Après chaque écriture du STATISTICS.md à la racine d'un projet Git, CAB MUST indexer uniquement ce fichier dans l'index Git ordinaire du projet et vérifier le contenu indexé avant de libérer la réservation de l'écrivain statistique. Cette opération partagée appartient à CAB et ne doit pas indexer les fichiers d'une session. Les rapports de change ne sont pas inclus dans cette exception.

#### Scenario: Écriture du global confirmée
- **WHEN** CAB modifie le rapport statistique global d'un projet Git réservé
- **THEN** CAB indexe immédiatement ce fichier sous le verrou Git et vérifie son contenu avant de terminer et libérer la réservation statistique.
- **AND** les autres entrées de l'index restent préservées.

#### Scenario: Indexation incertaine
- **WHEN** l'indexation n'est pas confirmée ou l'écrivain s'interrompt
- **THEN** CAB conserve la protection et son intention durable ; une reprise vérifie le fichier et l'index sans rejouer l'écriture.

#### Scenario: Projet sans dépôt Git
- **WHEN** le projet ne possède pas de dépôt Git
- **THEN** CAB enregistre l'indexation comme non applicable sans créer de dépôt.

### Requirement: Adoption explicite des RUN antérieurs
CAB MUST refuser toute capture historique inventée. Un administrateur explicitement autorisé MAY adopter les fichiers d'un RUN direct antérieur à la migration, après vérification de sa source native et de l'état Git. La capture MUST porter legacy-adoption et sa date réelle.

#### Scenario: Migration d'une session en cours
- **WHEN** un administrateur adopte les fichiers autorisés d'un ancien RUN vérifié
- **THEN** CAB les réserve et les prépare dans son index isolé sans prétendre avoir observé l'état initial historique.
- **AND** les nouveaux RUN et les fichiers réservés par une autre session ne peuvent pas contourner le protocole par cette entrée.
- **AND** la liste exacte, la révision et le statut Git attendus sont vérifiés avant adoption.
- **AND** les entrées déjà indexées ne sont absorbées que si leur empreinte approuvée reste identique ; les autres entrées sont préservées.

### Requirement: Preuve de livraison produite par CAB
CAB MUST produire la preuve de publication Git depuis les étapes confirmées, le tag réellement envoyé et son empreinte, au moyen d'un producteur interne ou explicitement délégué par l'administrateur pour ce RUN et cette version. Le modèle MUST NOT fabriquer cette preuve. Une release différée MUST NOT être attestée comme exécutée.

#### Scenario: Livraison Git vérifiée
- **WHEN** les envois et vérifications distantes sont confirmés et l'index est retiré de façon contrôlée
- **THEN** CAB atteste l'artefact Git avec le producteur de la politique de finalisation, en conservant les releases différées comme non exécutées.

### Requirement: Versions et tags de version sans préfixe
CAB MUST produire et persister les versions du projet et de release, ainsi que les nouveaux tags de version Git et de release, sans préfixe v. Une version transmise par la session MUST déterminer le tag ; à défaut, le tag par défaut MUST être égal à la version du projet.

#### Scenario: Version transmise ou défaut
- **WHEN** une session transmet une nouvelle version ou qu'un tag de version est demandé sans version fournie
- **THEN** CAB utilise respectivement la version transmise ou PROJECT_VERSION, sans ajouter de v.
- **AND** une saisie préfixée est refusée avant mutation et les lecteurs historiques restent compatibles sans renommer les anciens tags.

### Requirement: Indexation immédiate des documents de clôture
CAB MUST indexer chaque rapport statistique après son écriture, avant libération de sa réservation. Il MUST indexer immédiatement le BLOCKERS.md attribuable au RUN après sa création ou son amendement, sans absorber une réservation étrangère.

#### Scenario: Rapports et dépendance non satisfaite
- **WHEN** CAB produit les statistiques du change puis le global, ou observe un BLOCKERS.md attribuable au RUN
- **THEN** les seuls documents concernés sont indexés et leurs empreintes sont conservées.

### Requirement: Dernier commit confirmé avant clôture
Pour les RUN soumis au parcours historique de commit terminal, CAB MUST appliquer la politique de dernier commit et vérifier ses envois avant la clôture, en reliant les rapports et destinations au RUN et en protégeant les effets incertains. La clôture hôte sans livraison et la clôture du nouveau profil conservent localement les rapports. Le nouveau profil vérifie les preuves de publication applicables et les rapports locaux avant de rendre le RUN CLOSED.

#### Scenario: Clôture achevée
- **WHEN** les critères et la livraison Git du nouveau profil sont confirmés et le travail est terminé
- **THEN** CAB génère et vérifie les rapports locaux avant CLOSED, sans autre commit ni envoi distant.

#### Scenario: Clôture bloquée
- **WHEN** une session avec dépendances non satisfaites produit `BLOCKERS.md`
- **THEN** CAB conserve le change ouvert, son code non livré et les preuves du blocage. Le nouveau profil conserve les rapports localement pour une publication ultérieure autorisée.

#### Scenario: Échec ou réponse perdue
- **WHEN** un effet Git requis ne peut pas être confirmé
- **THEN** CAB expose l’étape et son reçu, conserve la clôture en attente et protège l’effet incertain contre le rejeu.

#### Scenario: Clôture hôte sans livraison
- **WHEN** le développement direct sans obligation de publication réunit les preuves requises
- **THEN** le reçu de clôture signale une fin sans livraison et les rapports restent accessibles localement.

### Requirement: Mesures terminales non récursives
CAB MUST générer les rapports finaux à partir des snapshots de fin des périodes closes. Le commit et les envois des métadonnées MUST NOT provoquer une boucle de régénération et de commits du même bilan.

#### Scenario: Publication du bilan figé
- **WHEN** la période de codage est terminée et le bilan terminal est publié
- **THEN** les observations postérieures ne modifient pas rétroactivement cette période et une reprise conserve le même reçu.

### Requirement: Tag de version déplacé par le moteur à la clôture
Lorsqu'un commit terminal est requis, CAB MUST déplacer automatiquement le tag
de version sur ce commit sans changer la version ni ajouter de v. Branche et tag
MUST être modifiés atomiquement avec valeurs attendues et vérification distante.
La clôture hôte explicitement sans livraison MUST NOT déplacer un tag.

#### Scenario: Commit terminal et tag concordants
- **WHEN** le dernier commit des statistiques et du BLOCKERS.md éventuel est créé
- **THEN** CAB déplace le tag de la version transmise, ou de PROJECT_VERSION à défaut, vers ce commit.
- **AND** l'envoi de la branche et du tag est atomique et le reçu confirme leur commit cible identique.

#### Scenario: Référence concurrente ou résultat indécis
- **WHEN** la branche ou le tag a changé depuis l'observation ou que l'envoi n'est pas confirmé
- **THEN** CAB préserve l'incertitude et ne déclare pas de clôture réussie ni ne force un déplacement non vérifié.

### Requirement: Centre de notifications global persistant
CAB MUST afficher une cloche permanente près du contrôle du thème, animée tant
que des notifications non lues existent. Les notifications MUST être stockées
dans `cab_notifications` et synchronisées via Electric pour les administrateurs.
L'expéditeur MUST être le nom du projet associé, ou CAB pour un message global.

#### Scenario: Lecture et navigation
- **WHEN** le développeur ouvre la cloche et parcourt les notifications
- **THEN** l'overview présente leur expéditeur et contenu avec flèches précédente/suivante
- **AND** chaque message affiché est supprimé de la base à sa première lecture
- **AND** les messages consultés restent parcourables dans cet overview jusqu'à sa fermeture
- **AND** fermer vide cet aperçu sans supprimer les messages jamais affichés

#### Scenario: Centre vide
- **WHEN** aucune notification n'existe
- **THEN** la cloche reste visible et ouvre une fenêtre indiquant l'absence de message

### Requirement: Questions interactives durables
CAB MUST pouvoir émettre une question avec plusieurs choix. Une question non
répondue MUST rester disponible après fermeture de l'overview. La réponse MUST
être validée, enregistrée une seule fois avec un reçu corrélé puis retirer la
question du centre. Une réponse MUST NOT exécuter une commande arbitraire.

#### Scenario: Réponse après réouverture
- **WHEN** une question lue est fermée puis rouverte sans réponse
- **THEN** ses choix restent proposés
- **AND** une réponse valide crée un reçu durable et retire la question
- **AND** une tentative concurrente contradictoire est refusée

### Requirement: Livraisons dans les notifications
CAB MUST supprimer l’affichage du journal CI/CD dans le bloc Git. CAB MUST présenter les étapes publiques et le résultat terminal de la livraison dans une notification attribuée au projet concerné. Il MUST NOT créer de notification ni de reçu de lecture pour un état en attente ou en cours.

#### Scenario: Résultat de livraison après lecture de son avancement
- **WHEN** un administrateur a consulté l’avancement dans le suivi de la livraison et celle-ci atteint un résultat terminal
- **THEN** seul le résultat terminal est publié dans le centre, avec les étapes et son horodatage
- **AND THEN** les détails de livraison ne sont plus affichés dans le bloc Git

#### Scenario: Mise à niveau avec anciennes notifications d’avancement
- **WHEN** une ancienne notification d’avancement ou son reçu reste en base
- **THEN** CAB retire ces seuls enregistrements et conserve les bilans terminaux

### Requirement: Nom du change dans le commit final
Le moteur CAB MUST utiliser l'identifiant du change comme message du commit
final de clôture, à la place du libellé générique des statistiques. Il MUST
conserver les garanties de commit unique et le déplacement du tag sans v.

#### Scenario: Clôture achevée ou bloquée
- **WHEN** CAB crée le commit final des statistiques et des dépendances éventuelles
- **THEN** le message du commit est l'identifiant du change concerné
- **AND** les commits historiques déjà publiés restent inchangés

### Requirement: Autorité de sélection de version

Le codeur MUST choisir la composante selon la spécification et la politique.
En direct le codeur déclare le numéro. En piloté l’orchestrateur MUST déclarer
le numéro choisi par le codeur et CAB MUST refuser un numéro différent.
Un numéro valide imposé par le développeur MUST primer et CAB MUST refuser
toute autre proposition ou sélection.

#### Scenario: Livraison directe sans numéro fourni
- **WHEN** le codeur a accusé réception du skill et déclare une version admissible
- **THEN** CAB enregistre le numéro, le choix du codeur et l’identité du déclarant.

#### Scenario: Livraison pilotée
- **WHEN** l’orchestrateur a accusé réception du skill et déclare le numéro choisi par le codeur
- **THEN** CAB enregistre les deux identités et la livraison exige le numéro déclaré.

### Requirement: Libération après travail hôte sans livraison
CAB MUST permettre au codeur de libérer les réservations de son RUN après
validation et indexation des fichiers, sans commit ni push. Le service MUST
vérifier leur concordance avec l'index isolé, conserver cet index et ses objets,
et refuser une libération si une livraison ou un effet incertain existe.

#### Scenario: Commit manuel après validation hôte
- **WHEN** le codeur libère ses fichiers validés et indexés sans CI/CD
- **THEN** CAB retire uniquement ses réservations actives et conserve un reçu idempotent
- **AND** le commit manuel ne reste plus bloqué par ces réservations
- **AND** les réservations des autres sessions restent protégées

#### Scenario: Modifications pas encore indexées
- **WHEN** un fichier réservé diffère de l'index de session ou n'y figure pas
- **THEN** CAB refuse de libérer les réservations

### Requirement: Édition des métadonnées depuis le détail d'un commit
CAB MUST proposer Éditer à côté de Fermer dans le détail d'un commit local.
L'overview MUST permettre de modifier message, auteur, courriel, date avec
fuseau, tag et description du tag. Message et description du tag MUST être
distincts. L'historique parent MUST rester ouvert et être actualisé après édition.

#### Scenario: Édition d'un commit de l'historique
- **WHEN** le développeur valide le formulaire d'édition
- **THEN** CAB réécrit le commit choisi et ses descendants sur la branche locale
- **AND** les arbres des commits, l'index et les fichiers de travail restent identiques
- **AND** les autres branches et dépôts distants restent inchangés
- **AND** les tags locaux concernés suivent les nouveaux commits

#### Scenario: Préservation de l'association OpenSpec pendant l'édition

- **WHEN** le développeur modifie le message d'un commit associé à un change OpenSpec
- **THEN** CAB vérifie que le message soumis maintient la valeur effective du trailer `OpenSpec-Change` utilisée par l'historique
- **AND** CAB refuse toute perte ou modification de l'association avec un diagnostic explicite avant d'écrire un objet Git ou de déplacer une référence

#### Scenario: Édition ou création d'un tag
- **WHEN** un nom et une description de tag sont fournis
- **THEN** CAB crée ou modifie le tag choisi avec cette description
- **AND** un nom vide supprime le tag choisi et une description sans nom est refusée

#### Scenario: Éditeur commun depuis la ligne Tag
- **WHEN** le développeur clique sur un tag du bloc Git ou sur l'ajout d'un tag
- **THEN** CAB ouvre le même overview complet de métadonnées que depuis l'historique
- **AND** le tag cliqué est présélectionné ou le nom proposé suit le défaut du projet
- **AND** la corbeille conserve son parcours de suppression directe du tag
- **AND** le sélecteur Tag à éditer reste visible sans tag existant avec le choix Créer un nouveau tag

#### Scenario: Édition depuis le dernier commit
- **WHEN** le développeur clique sur Éditer dans l'overview Dernier commit
- **THEN** CAB ouvre l'éditeur commun dans un second overview
- **AND** fermer ou annuler ce second overview conserve le détail du commit ouvert
- **AND** après enregistrement le détail du commit est actualisé

#### Scenario: Métadonnées du futur commit
- **WHEN** le développeur ouvre Nouveau commit depuis le titre du bloc Git
- **THEN** CAB propose message, auteur, courriel, date, tag et description du tag
- **AND** l'auteur et le courriel proviennent du projet et la date est préremplie
- **AND** les valeurs saisies s'appliquent au commit créé et à son tag
- **AND** message du commit et description du tag restent indépendants
- **AND** le suivi console et la confirmation de déplacement d'un tag existant sont conservés

#### Scenario: Concurrence ou signature protégée
- **WHEN** HEAD, branche ou tags ont changé depuis la lecture, ou une signature serait invalidée
- **THEN** CAB refuse l'édition avant de déplacer une référence
- **AND** un reçu incertain n'est pas rejoué automatiquement

### Requirement: Navigation de l'accueil Projets
La page /projects MUST remplacer son titre central Projets par une maison
cliquable vers cette même page, dans une barre de navigation utilisant la même
présentation et le même séparateur horizontal que les pages d'un projet.

#### Scenario: Accueil de la zone
- **WHEN** le développeur ouvre /projects sans projet sélectionné
- **THEN** la maison remplace le titre central et renvoie vers /projects
- **AND** le séparateur horizontal reprend la présentation des menus d'un projet

### Requirement: Retour depuis le titre latéral Projets
Le libellé Projets du menu latéral MUST être un lien vers /projects sur toutes
les pages qui utilisent cette barre latérale.

#### Scenario: Retour à la liste
- **WHEN** le développeur clique sur Projets dans la colonne gauche d'un projet ou d'une sous-page
- **THEN** CAB revient à /projects sans modifier le projet

### Requirement: Tableau global des sessions de projets
CAB MUST proposer Sessions dans le menu de /projects et exposer la page
/projects/sessions. Cette page MUST proposer les onglets Ouvertes, Archivées puis Épinglées
avec la présentation des onglets de la page Binaires. Ouvertes MUST être
l’onglet par défaut et reprendre le tableau des sessions par projet avec une
colonne Projets contenant son identifiant cliquable vers son accueil. Archivées
MUST afficher les archives des projets accessibles avec cette même colonne.

#### Scenario: Sessions de plusieurs projets
- **WHEN** le développeur ouvre /projects/sessions
- **THEN** les sessions non archivées des projets accessibles apparaissent dans le tableau
- **AND** la colonne Projets mène à l'accueil de chaque projet
- **AND** les liens RUN et actions restent rattachés au bon projet

#### Scenario: Affichage des sessions archivées
- **WHEN** le développeur sélectionne Archivées sur la page Sessions
- **THEN** les archives des projets accessibles apparaissent dans le tableau de la page Sessions
- **AND** le développeur peut revenir au tableau des sessions ouvertes en sélectionnant Ouvertes

### Requirement: Onglets des sessions d’un projet
La page /projects/{projectId}/sessions MUST proposer les onglets Ouvertes, Archivées puis Épinglées avec la même présentation que
la page globale des sessions. Chaque onglet MUST se limiter au projet sélectionné.

Les deux vues MUST partager la présentation des tableaux Sessions. Le tableau global MUST conserver Projets en tête. Les actions restent propres à l’état de la session.

#### Scenario: Présentation des colonnes
- **WHEN** le développeur ouvre un onglet Sessions dans l’une des deux vues
- **THEN** les colonnes suivent cet ordre après Projets s’il est affiché : étoile, RUN et Session, Lot, Change, Profil, État, Étapes validées, Tâches validées, Horodatage, Durée, Coût et Actions
- **AND** les en-têtes RUN et Session, Étapes validées et Tâches validées sont rendus chacun sur deux lignes.

#### Scenario: Sessions d’un projet sélectionné
- **WHEN** le développeur ouvre la page Sessions d’un projet
- **THEN** Ouvertes est sélectionné et affiche les sessions ouvertes du projet
- **AND** Archivées affiche les sessions archivées de ce même projet

#### Scenario: Retour depuis un RUN remplacé
- **WHEN** le développeur clique sur le lien de retour aux archives dans le détail d’un RUN remplacé
- **THEN** CAB ouvre l’onglet Archivées de la page Sessions du projet correspondant

#### Scenario: Lire et actualiser les totaux d’un RUN
- **WHEN** le développeur consulte l’onglet Ouvertes ou Archivées
- **THEN** les trois dernières colonnes sont Durée, Coût et Actions
- **AND** la durée cumulée, son indicateur de complétude et le coût total correspondent à « Totale de tous les cycles » du Résumé du RUN
- **AND** la durée partielle et l’absence de mesure restent identifiables, et le coût est affiché avec quatre décimales
- **AND** CAB MUST persister ces valeurs par RUN dans la session de codage, reprendre l’historique à partir des mesures disponibles et fournir les valeurs dans Electric et dans la lecture initiale des archives
- **WHEN** CAB persiste une nouvelle mesure affectant les totaux
- **THEN** Electric actualise les cellules du RUN sans rechargement de la page

### Requirement: Portée et actualisation des sessions globales
Le flux Electric global MUST être authentifié et calculer sa portée côté
serveur. Les acteurs non administrateurs MUST recevoir uniquement les projets
autorisés. Les sessions MUST être actualisées sans rechargement de la page.

#### Scenario: Acteur limité
- **WHEN** un acteur demande le flux global avec des paramètres de table ou de filtre arbitraires
- **THEN** CAB conserve la projection et le filtre de projets autorisés calculés côté serveur
- **AND** aucun projet autorisé implique un résultat vide
- **AND** une demande non authentifiée ne transmet aucune requête à Electric

#### Scenario: Changement d'étape
- **WHEN** une session visible change d'étape en base
- **THEN** la ligne correspondante est actualisée par Electric sans rechargement

### Requirement: Nouvelle réservation d'un snapshot libéré
CAB MUST pouvoir réserver un fichier déjà libéré par le même acteur et la même
session native si son index protégé, son empreinte et le contenu du fichier
correspondent toujours au reçu de libération. Les modifications nouvelles et
les réservations étrangères MUST rester protégées.

#### Scenario: Évolution hôte successive
- **WHEN** une nouvelle évolution réserve un fichier modifié mais déjà validé et libéré dans cette session
- **THEN** CAB autorise la reprise seulement après vérification de son snapshot conservé
- **AND** un contenu changé depuis sa libération est refusé

### Requirement: Archives globales des projets
CAB MUST retirer les entrées Archives des menus Projets et Projet. Les URL
/projects/archives et /projects/{projectId}/archives MUST cesser d’afficher une
page Archives dédiée.

#### Scenario: Archives de plusieurs projets
- **WHEN** le développeur sélectionne Archivées dans les Sessions globales
- **THEN** les archives de ses projets accessibles sont affichées
- **AND** la colonne Projets mène à l’accueil correspondant
- **AND** les liens RUN et les actions restent rattachés au bon projet

#### Scenario: Adresses et menus des anciennes pages
- **WHEN** le développeur consulte les menus Projets et Projet ou ouvre l’une des anciennes adresses
- **THEN** aucun menu ne mène à une page Archives dédiée
- **AND** aucune ancienne adresse ne présente de page Archives dédiée

### Requirement: Pagination à dix lignes
Les listes Sessions et Archives, globales et par projet, MUST afficher au plus
dix lignes par défaut, ou la limite réglée dans Interface. Elles MUST proposer
Premier, Précédent, Page X / Y, Suivant et Dernier. Les archives MUST être
paginées côté serveur après filtrage des autorisations.

#### Scenario: Parcours complet
- **WHEN** le nombre d’éléments dépasse la taille de page choisie
- **THEN** les pages permettent de parcourir tous les éléments autorisés sans omission
- **AND** les commandes indisponibles sont désactivées et une page devenue inexistante est ramenée à la dernière.

### Requirement: Portée des archives et actualisation
CAB MUST filtrer les archives et leur flux Electric selon les projets autorisés
de l'acteur actif. Le client MUST NOT pouvoir remplacer le filtre serveur.

#### Scenario: Consultation et changements
- **WHEN** une archive est ajoutée ou retirée dans le périmètre autorisé
- **THEN** le tableau est actualisé via Electric avec le rafraîchissement de secours existant
- **AND** les acteurs inactifs, non authentifiés ou sans projet n'obtiennent aucune archive

### Requirement: Clôture hôte validée sans livraison
Sur autorisation administrative explicite, un RUN direct de développement sans
obligation de publication ou installation MUST pouvoir être déclaré sans
livraison après libération de son index. Archive, preuves courantes et rapports
MUST rester obligatoires. Le reçu CLOSED MUST déclarer delivered=false.

#### Scenario: Travail hôte achevé
- **WHEN** l'autorité déclare ce mode sur un index libéré sans effet protégé ni livraison commencée
- **THEN** le processeur normal clôture seulement après vérification des preuves et de l'archive
- **AND** les rapports sont indexés, l'index est conservé et aucun commit, tag ou push n'est effectué

#### Scenario: Réservation pendant la préparation d'archive
- **WHEN** des fichiers restent réservés par le RUN
- **THEN** la clôture attend leur indexation puis leur libération
- **AND** une reprise explicite d'un index libéré n'est admise que si son snapshot conservé est inchangé

### Requirement: Révision des critères avant qualification
Une autorité administrative MUST pouvoir réviser les critères avant toute
opération ou preuve avec empreintes attendues et motif explicite. L'ancien
contrat MUST être conservé ; commandes, producteurs et revue MUST rester inchangés.

#### Scenario: Précision de la demande avant contrôle
- **WHEN** le développeur précise dix lignes au lieu de vingt-cinq avant toute qualification
- **THEN** CAB conserve le contrat précédent et exige une nouvelle preuve du contrat révisé
- **AND** opération, preuve, gel, import, revue ou effet protégé interdisent cette révision
- **AND** un doublon identique conserve le reçu tandis qu'un contenu contradictoire est refusé

### Requirement: Annulation prouvée d'une initialisation d'index non publiée
Un administrateur MUST pouvoir régulariser un essai d'indexation UNKNOWN limité
à la préparation si l'index est identique à sa base et aucune référence de
snapshot n'existe. Le reçu original MUST rester intact et l'index de base MUST
être conservé en sauvegarde. Ce parcours MUST NOT rejouer l'essai original.

#### Scenario: Aucun fichier n'a été indexé
- **WHEN** l'administrateur cible l'effet avec empreinte attendue et autorisation explicite
- **THEN** CAB vérifie absence de verrou, de snapshot et d'autres effets protégés
- **AND** il conserve le reçu original, annule cet essai et permet un nouvel essai distinct
- **AND** toute donnée indexée ou référence existante interdit cette annulation

### Requirement: Liaison native et connecteur distingués
CAB MUST retourner séparément la liaison du journal natif et celle du connecteur authentifié. Il MUST NOT présenter une liaison de journal seule comme une autorisation Git. Une réparation MUST préserver les identités et les effets indécis, sans rejouer de requête métier.

#### Scenario: Journal lié sans worker reconnu
- **WHEN** le journal est vérifié mais le worker appelant ne correspond à aucun connecteur vivant authentifié
- **THEN** `native.bind` indique `connector_bound=false` et les opérations Git restent refusées.

#### Scenario: Worker réel reconnu
- **WHEN** le worker appelant appartient au relais authentifié enregistré et la liaison de RUN est admissible
- **THEN** `native.bind` indique `connector_bound=true` et le contexte Git identifie ce seul RUN.

#### Scenario: Récupération du couple réel sans heartbeat observé
- **WHEN** le worker authentifié et son parent CAB sont vérifiés par UID, agent, PPID, PID/start/boot, sans registre concurrent ni liaison de RUN incompatible
- **THEN** CAB peut créer une observation conservatrice `OBSERVED` permettant le rattachement du RUN vérifié ; versions et catalogue restent inconnus, incertitude vraie, sans prétendre à un heartbeat ou une disponibilité CABU.

#### Scenario: Heartbeat réel après récupération
- **WHEN** le parent authentifié fournit ensuite son vrai heartbeat pour le même couple kernel
- **THEN** CAB adopte atomiquement la liaison dans le registre du heartbeat, conserve l'ancienne observation `SUPERSEDED` et garantit un seul connecteur sélectionnable.

### Requirement: Contestation administrative d'un contrôle non probant
CAB MUST permettre à un administrateur authentifié de contester une preuve CAB de contrôle courant en désignant RUN, check, opération, preuve et leurs empreintes exactes. Il MUST conserver les originaux, l'autorité, la raison et l'autorisation dans un événement durable, exclure cette preuve et incrémenter la révision du seul contrôle après correction de son argv. Critères, producteurs et revue MUST rester inchangés. La contestation MUST NOT exécuter de commande ni lever une protection.

#### Scenario: Contrôle réussi sans test découvert
- **WHEN** l'administrateur démontre que la réussite courante ne mesure pas le critère et transmet un argv corrigé
- **THEN** CAB conserve le reçu initial intact, exclut la preuve contestée et exige une nouvelle exécution à la nouvelle révision ; la seule preuve contestée ne permet aucune clôture.

#### Scenario: Répétition et concurrence
- **WHEN** une demande identique est répétée ou une demande concurrente porte une empreinte périmée
- **THEN** CAB retourne le même reçu dans le premier cas et refuse le second ; aucun autre contrôle n'est modifié.

#### Scenario: Frontière protégée
- **WHEN** un effet est indécis, un bail détenu, le RUN gelé, importé, revu ou clôturé
- **THEN** CAB refuse la contestation et conserve toutes les protections et preuves.

### Requirement: Récupération autonome bornée du parcours de livraison
CAB MUST permettre une correction administrative de préqualification `development` vers `delivery` uniquement avant toute opération ou preuve et si une publication est déjà cadrée. Les critères, checks, producteurs et revue MUST rester inchangés ; empreintes, historique et protections MUST être conservés. CAB MUST inclure les rapports CAB vérifiés des archives validées appartenant explicitement au lot de la même session, sans réservation ou édition des statistiques par le LLM.

#### Scenario: Admission de livraison corrigée avant qualification
- **WHEN** l'administrateur transmet les empreintes exactes, l'autorisation et `nature=delivery` avant opération, preuve, effet, bail, revue, gel ou import, avec publication déjà cadrée
- **THEN** CAB conserve le contrat initial, corrige seulement la nature, exige les nouvelles preuves et refuse toute autre transition.

#### Scenario: Rapports générés des archives du lot
- **WHEN** des archives de RUN CLOSED prouvés du même projet, acteur et SID ont proposal.md et tasks.md réservés dans l'index courant
- **THEN** CAB inclut leurs rapports générés prêts, sans override, dont le SHA entier correspond au fichier vérifié ; une réservation contradictoire ou un contenu modifié empêche son adoption et aucun rapport étranger n'est absorbé.

#### Scenario: Réservation après archivage vérifié
- **WHEN** la réconciliation officielle du même RUN constate une archive unique réelle et l'absence de la source, avec les anciens chemins réservés dans le même index, acteur et session
- **THEN** CAB reconnaît automatiquement les mêmes fichiers relatifs sous leur chemin d'archive, conserve la provenance dans le reçu de réservation et refuse toute cible non régulière, étrangère ou concurrente ; les captures initiales restent intactes.

### Requirement: Récupération statistique sur état initial prouvé
CAB MUST réconcilier uniquement une publication arrêtée dont l'état avant des fichiers et de l'index est vérifié sous verrous. Le propriétaire MUST être arrêté ou localement inactif avec identité exacte. CAB MUST conserver UNKNOWN et son empreinte dans un événement, classer FAILED_NO_CHANGE sans succès ni rejeu et poursuivre la finalisation normale. Toute ambiguïté MUST rester protégée.

#### Scenario: Écriture non retenue
- **WHEN** propriétaire et écrivain sont arrêtés et fichier/index correspondent à leurs états avant vérifiés sans activité concurrente
- **THEN** CAB enregistre FAILED_NO_CHANGE, conserve le constat UNKNOWN et ne rejoue aucune écriture.

#### Scenario: Propriétaire local après sortie de son exécution
- **WHEN** l'identité du processus propriétaire est celle du processus courant, le job n'est plus ACTIVE sous les verrous et tous les autres constats d'état avant sont prouvés
- **THEN** CAB peut réconcilier sans redémarrage du processus, en distinguant l'arrêt de l'exécution de celui du processus ; un job ACTIVE ou un propriétaire extérieur vivant reste refusé.

### Requirement: Paquets publics utilisables indépendamment de l’umask du service
CAB MUST borner l’umask au seul subprocess de build et conserver celle du service. Avant APT, CABU MUST refuser un paquet dont les fichiers et répertoires publics attendus ne disposent pas des droits de lecture/exécution requis. Les chemins privés MUST rester hors correction.

#### Scenario: Service sous umask restrictive
- **WHEN** le service construit un paquet sous umask077
- **THEN** les données publiques du paquet restent0644 et les répertoires0755, sans changement de l’umask du parent.

#### Scenario: Paquet privatisé
- **WHEN** un paquet présente un fichier public0600 ou un répertoire0700
- **THEN** CABU refuse avant toute invocation APT et conserve le motif vérifiable.

### Requirement: Acquittement de négociation observé par le relais
Après une réponse initialize réussie observée, CAB MUST reconnaître un premier appel du client comme acquittement suffisant pour superviser son worker possédé, même sans notification initialized. Le relais MUST conserver les identités, les résultats indécis et l’interdiction de rejeu métier.

#### Scenario: Client sans notification initialized
- **WHEN** le client négocie avec succès puis envoie tools/list sans notification initialized
- **THEN** le relais reste capable de recharger son worker arrêté à frontière sûre sans rejouer une requête métier.

### Requirement: Autorisation de reprise nécessaire à CABU
Une demande CABU authentifiée MUST autoriser les reprises nécessaires de son instance observée, pour son UID et sa version, sans confirmation supplémentaire. Le service MUST conserver ce périmètre et sa provenance dans le reçu. Une autorisation révoquée, une instance divergente ou un effet incertain MUST bloquer la reprise sans rejeu. L’autorisation MUST NOT prouver la disponibilité technique ni la reconnexion.

#### Scenario: Reprise dans la mise à jour autorisée
- **WHEN** le paquet est vérifié et la même instance atteint une frontière sûre
- **THEN** CAB admet sa reprise nécessaire sans nouvelle confirmation et conserve un reçu corrélé

#### Scenario: Révocation avant dispatch
- **WHEN** le demandeur révoque cabu_recovery_authorized avant une reprise en attente
- **THEN** CAB bloque son dispatch sans changer la génération fournisseur ni rejouer un effet

#### Scenario: Ancien reçu ou instance étrangère
- **WHEN** le reçu ne porte pas d’instance observée ou la cible diffère
- **THEN** CAB expose le motif technique sans inventer d’autorisation ni demander une confirmation répétitive

### Requirement: Admission explicite d'un fichier préexistant
CAB MUST permettre une admission ciblée des fichiers réguliers préexistants explicitement autorisés dans un RUN natif. Le propriétaire décide en direct et l’orchestrateur désigné décide en piloté. Un CAS et un reçu idempotent MUST lier contexte et empreintes observés. Baseline, fichiers, index et preuves MUST rester inchangés. La réservation native MUST revérifier le contexte du chemin et tracer l'autorisation.

#### Scenario: Inspection administrative sans contenu
- **WHEN** l’autorité du RUN inspecte des chemins littéraux cadrés
- **THEN** CAB restitue identité du RUN/SID, cadrage, révision, baseline, HEAD, index, statuts et empreintes des fichiers, sans leur contenu ni modification

#### Scenario: DEVOPS.md préexistant explicitement autorisé
- **WHEN** l’autorité du RUN autorise l'état exact de DEVOPS.md dans le mandat après inspection
- **THEN** le codeur peut le réserver dans le même RUN/SID et la baseline initiale reste inchangée

#### Scenario: Source ou contexte modifiés
- **WHEN** le fichier, HEAD, l'index, le cadrage ou la baseline ne correspond plus à l'état autorisé
- **THEN** la prise en charge est refusée, sans adoption implicite ou restauration d'une ancienne autorisation

#### Scenario: Frontière protégée ou donnée étrangère
- **WHEN** un effet est indécis, un bail détenu, un fichier réservé, un gel/import/revue/clôture applicable, un lien ou un contenu déjà modifié dans l'index partagé
- **THEN** l'admission est refusée et les états et données restent protégés

#### Scenario: Répétition administrative
- **WHEN** une demande identique est répétée ou une autre entrée réutilise son request_id
- **THEN** CAB retourne le même reçu dans le premier cas et refuse le conflit dans le second

#### Scenario: Autorité d'écriture en session pilotée
- **WHEN** le codeur piloté veut inclure un fichier préexistant
- **THEN** l’orchestrateur désigné doit approuver son état exact avant réservation

### Requirement: Baseline historique et propreté actuelle distinguées
Un statut dirty historique MUST NOT empêcher une réservation lorsque le chemin actuellement propre correspond aux octets du HEAD observé et au mode exécutable si Git le suit. CAB MUST respecter core.filemode=false sans changer les permissions ni la configuration. CAB MUST journaliser ce constat sans modifier la baseline ni reconstruire le contenu historique.

#### Scenario: Modifications précédentes publiées
- **WHEN** un chemin dirty à la capture initiale est désormais propre et identique à HEAD selon les règles de suivi Git
- **THEN** CAB autorise sa réservation actuelle et conserve le constat historique

#### Scenario: Mode exécutable ignoré par Git
- **WHEN** core.filemode=false, les octets correspondent à HEAD et seul le bit exécutable diffère
- **THEN** CAB autorise la réservation sans chmod, changement de configuration ou de baseline

#### Scenario: Statut clean sans concordance de contenu
- **WHEN** le statut masque des octets différents de HEAD, même avec core.filemode=false
- **THEN** CAB refuse la prise en charge automatique

#### Scenario: Mode suivi ou configuration instable
- **WHEN** Git suit un mode divergent ou la configuration est invalide ou change pendant la comparaison
- **THEN** CAB refuse la prise en charge automatique

### Requirement: Rapport réel d’une session canonique
Un RUN de livraison sans dossier de change MUST produire son rapport sous statistics/runs/<identité>/STATISTICS.md s’il cadre une spécification canonique réelle. Le chemin MUST dériver du projet, RUN, SID et génération. CAB MUST projeter le maître local en PG, borner ses mesures au RUN et conserver N/A. Un ChangeSource disparu MUST NOT devenir un repli canonique.

#### Scenario: Livraison canonique prouvée
- **WHEN** les preuves courantes sont acquises sans dossier de change et la spécification canonique cadrée existe
- **THEN** CAB produit un rapport réel sans créer ChangeSource, tâches ou archive artificiels

#### Scenario: Rapport de session et global
- **WHEN** CAB publie le rapport canonique puis le global
- **THEN** il indexe les seuls documents concernés, conserve leurs empreintes et inclut le maître une seule fois sans compter les autres RUN

#### Scenario: Source disparue ou document étranger
- **WHEN** un ancien ChangeSource a disparu ou la cible appartient à un autre RUN ou à une réservation étrangère
- **THEN** CAB conserve le blocage et ne remplace aucun document ou contexte

### Requirement: Clôture canonique confirmée par le moteur
CAB MUST utiliser son moteur de commit terminal pour publier le rapport canonique et le global avant CLOSED. Il MUST vérifier le namespace exact du RUN et conserver les protections des états inconnus. La reprise MUST NOT réexécuter la livraison ni retirer l’exigence de publication terminale.

#### Scenario: Rapport prêt après livraison
- **WHEN** le rapport canonique réel est publié et indexé après une livraison confirmée
- **THEN** CAB effectue le seul commit terminal et vérifie ses destinations avant clôture

#### Scenario: Commit terminal indécis
- **WHEN** le commit terminal ou son envoi est UNKNOWN
- **THEN** CAB conserve le reçu et expose le blocage sans créer une nouvelle livraison ou un autre commit

### Requirement: Visibilité des blocages postérieurs au dossier
La consultation de finalisation MUST exposer les manques persistés après le dossier de preuves, avec la phase réelle et les actions correspondantes. Elle MUST NOT annoncer READY tant qu’un rapport ou commit terminal requis reste bloqué. Seule une progression réelle MAY retirer cette attente.

#### Scenario: Rapport manquant malgré preuves valides
- **WHEN** le dossier est valide et la phase FINALIZING attend un rapport ou un commit
- **THEN** le statut et la réévaluation affichent cette attente au lieu d’un faux READY

### Requirement: Registre PostgreSQL des incidents CCAB
Les déclarations d’incident CCAB MUST être stockées dans la table PostgreSQL ccab avec identifiant, catégorie, résumé, preuves, état, claim, résolution, date et relations projet/RUN. La migration de la table existante MUST préserver toutes les données. Les commandes CCAB et leur contrat de consultation historique MUST rester compatibles.

#### Scenario: Conservation du registre
- **WHEN** la migration vers ccab est appliquée
- **THEN** les déclarations existantes conservent leurs identifiants, preuves, claims et résolutions

### Requirement: Tableau des incidents du projet
La page Incidents MUST offrir un tableau responsive limité aux projets autorisés. « En cours », sélectionné par défaut, MUST afficher tous les états sauf `RESOLVED`. « Résolus » MUST afficher uniquement `RESOLVED`. La recherche et la pagination MUST s’appliquer à l’onglet sélectionné. L’API du registre sans filtre d’onglet MUST couvrir tous les états.

#### Scenario: Consultation d’un projet
- **WHEN** un utilisateur ouvre la page Incidents d’un projet autorisé
- **THEN** l’onglet « En cours » est sélectionné et le tableau présente ses déclarations en cours avec identifiant, catégorie, résumé, état, date, responsable et nombre de preuves

#### Scenario: Consultation des incidents résolus
- **WHEN** l’utilisateur sélectionne l’onglet « Résolus »
- **THEN** il voit uniquement les déclarations résolues et le tableau revient à la première page en conservant la recherche

#### Scenario: Changement d’état d’un incident
- **WHEN** un incident change d’état et le tableau actualise ses données
- **THEN** l’incident relève de l’onglet correspondant à son nouvel état et l’onglet sélectionné reste actif

### Requirement: Détail d’une déclaration CCAB
L’identifiant d’une déclaration MUST ouvrir une fenêtre en lecture seule contenant son résumé, ses preuves, son claim et sa résolution. La déclaration complète MUST être consultable sans modifier son état.

#### Scenario: Ouverture du détail
- **WHEN** un utilisateur sélectionne une déclaration dans le tableau
- **THEN** CAB affiche son détail complet sans prendre ni résoudre l’incident

### Requirement: Reprise bornée du commit non émis
CAB MUST inspecter et reprendre, sous l’autorité du profil de reprise applicable, le même reçu PARTIAL dont le commit a échoué avant les références. Le CAS MUST lier RUN/SID/génération/acteur, état autorisé, projet, source, politique, HEAD/index/réservations et version. L’échec et son reçu MUST rester conservés ; seule une nouvelle tentative corrélée du commit MAY être admise. Version et projection MUST NOT être rejouées.

#### Scenario: Même livraison après conflit de version
- **WHEN** le commit est FAILED avant références et toutes les étapes aval restent non émises
- **THEN** CAB admet une nouvelle tentative corrélée après inspection et CAS exacts sans recréer une livraison. Une extension de portée ou une résolution de conflit conserve son régime d’autorisation propre

#### Scenario: État fermé, incertain ou protégé
- **WHEN** le RUN est CLOSED, BLOCKED ou FINALIZING, ou un effet est UNKNOWN, un bail ou une opération reste actif
- **THEN** CAB refuse la reprise et conserve tous les reçus et protections

#### Scenario: Réponse perdue ou appels concurrents
- **WHEN** la même demande est répétée après perte de réponse ou présentée simultanément
- **THEN** CAB retourne le même reçu sans déclencher une seconde tentative et refuse toute entrée différente sous le même identifiant

#### Scenario: Nouveau passage après commit récupéré
- **WHEN** la reprise réussit le commit d’une livraison suivie par un passage Publication déjà fermé
- **THEN** CAB crée un passage de reprise distinct et y rattache le commit récupéré avant toute opération aval
- **AND** la livraison, le passage en échec et les reçus antérieurs conservent leur identité.

#### Scenario: Dépendance du moteur indisponible avant admission
- **WHEN** le moteur de livraison ne peut charger une fonction indispensable au commit
- **THEN** CAB MUST refuser l’admission avant tout changement de version ou dispatch et indiquer la dépendance indisponible.

#### Scenario: Arrêt après admission avec commit non dispatché
- **WHEN** le reçu est UNKNOWN, l’exécuteur est arrêté, aucun effet de commit ou aval n’a été émis et le CAS du lot et des références concorde
- **THEN** CAB MAY admettre sous autorité administrative une nouvelle tentative du seul commit sur le même reçu, avec un identifiant distinct
- **AND** CAB MUST conserver le constat et le reçu d’origine et refuser tout changement concurrent ou toute divergence du CAS.

### Requirement: Résolution explicite et limitée des conflits
CAB MAY résoudre automatiquement un scalaire de version déclaré égal à la cible si tout autre contenu et le mode sont identiques à HEAD. Un conflit de code MUST rester refusé sauf résolution manuelle portant chemin réservé, OID/modes et diff exacts approuvés par propriétaire et responsable. Le CAS MUST lier les références de revue ; CAB MUST NOT effectuer un choix ours implicite.

#### Scenario: Métadonnée de version seule
- **WHEN** seul le scalaire de version change vers la version déjà admise
- **THEN** CAB applique ce scalaire au seul candidat en conservant tout le reste de HEAD

#### Scenario: Résolution manuelle revue
- **WHEN** les références et empreintes exactes des blobs et du diff ont été approuvées
- **THEN** CAB applique uniquement ces résolutions nommées dans l’index candidat et refuse tout chemin ou blob divergent

### Requirement: Contexte revérifié avant l’effet de reprise
Le worker MUST reprendre le même verrou Git, réobserver le CAS admis et normaliser seulement ses propres transitions corrélées avant prepare ou commit. Une divergence de HEAD, source, version ou périmètre MUST refuser l’effet. La continuation MUST exécuter seulement les étapes aval jamais émises et conserver le parcours normal sans double dispatch.

#### Scenario: Contexte changé après admission
- **WHEN** HEAD, source ou version locale change entre admission et worker
- **THEN** aucun commit, mutation de version ou projection n’est exécuté et CAB expose le refus

#### Scenario: Continuation et parcours normal
- **WHEN** le commit unique est confirmé
- **THEN** forges, build, vérification et clôture sont poursuivis une seule fois dans le même reçu

### Requirement: Suppression manuelle d’une déclaration CCAB résolue

Un administrateur MUST pouvoir supprimer une seule déclaration résolue depuis le tableau Incidents du projet après confirmation nominative. Le serveur MUST vérifier le projet, l’état et la révision sous verrou. Il MUST conserver une trace de l’action.

#### Scenario: Déclaration résolue et confirmée
- **WHEN** l’administrateur confirme une déclaration résolue dont la révision est inchangée
- **THEN** CAB retire cette seule déclaration et actualise le tableau

#### Scenario: Déclaration ouverte, différente ou modifiée
- **WHEN** l’utilisateur cible une déclaration non résolue, rattachée à un autre projet ou modifiée depuis la confirmation
- **THEN** CAB refuse la suppression

### Requirement: Clôture d’un RUN avec un change OpenSpec

Un RUN de codage MUST NOT passer à CLOSED tant que son change OpenSpec est actif ou que son archive ne prouve pas la résolution de toutes ses tâches. Les preuves de livraison MUST NOT remplacer l’archive. Une clôture historique incohérente MUST garder son reçu et signaler l’écart.

#### Scenario: Livraison terminée et change actif
- **WHEN** les vérifications et la livraison ont réussi mais le change OpenSpec existe encore
- **THEN** CAB conserve le RUN ouvert et signale l’archive attendue

#### Scenario: Dépendance non satisfaisante
- **WHEN** le responsable arrête le RUN et identifie ses dépendances non satisfaites
- **THEN** CAB produit BLOCKERS.md pour le change actif et enregistre BLOCKED avec le chemin et l’empreinte du rapport

### Requirement: Version du worker observée au démarrage
Le relais MUST publier la version attestée par son worker courant. Il MUST obtenir un catalogue réel avant l’état READY.

#### Scenario: Moteur lancé avant catalogue
- **WHEN** le worker courant fournit sa version avant la fin de la lecture du catalogue
- **THEN** le heartbeat publie cette version et le statut CATALOG_PENDING

#### Scenario: Mise à jour suivante après relance confirmée
- **WHEN** le même frontend relancé demande une version plus récente vérifiée et l’ancien reçu attend les connexions
- **THEN** CAB conserve le reçu antérieur et admet la nouvelle demande sans rejouer l’ancien effet

### Requirement: Reprise d’une instance dont l’exécutable a été remplacé
CABU MUST conserver l’identité noyau de l’instance ciblée et vérifier le chemin de son binaire installé avant relance. Il MUST préserver les effets incertains et les anciens reçus.

#### Scenario: Ancien exécutable marqué supprimé par Linux
- **WHEN** le processus graphique conserve l’ancien inode et que le binaire de remplacement est installé à un chemin système protégé
- **THEN** CAB conserve l’identité du processus à arrêter et utilise le binaire de remplacement pour sa relance

#### Scenario: Nouveau paquet après une reprise non commencée
- **WHEN** le même demandeur demande la reprise d’une version plus récente déjà installée et vérifiée
- **THEN** CAB peut libérer le créneau du reçu antérieur bloqué si aucun redémarrage n’a été engagé, et conserve le reçu initial

### Requirement: Génération de paquet dans la définition MCP
CAB MUST conserver CAB_MCP_PACKAGE_VERSION dans l’environnement de sa déclaration MCP gérée. La valeur MUST être stable à version inchangée et suivre la version du paquet. Les autres données et secrets MUST rester préservés. Le marqueur MUST NOT valoir preuve de reconnexion ; une session d’origine MUST fournir une nouvelle négociation et un catalogue réellement observés avant READY.

#### Scenario: Nouvelle version
- **WHEN** CAB active une nouvelle version du paquet
- **THEN** sa définition MCP porte la nouvelle génération et le client peut renouveler la connexion à sa frontière native sûre

#### Scenario: Réconciliation idempotente
- **WHEN** la même version est réconciliée à nouveau
- **THEN** la définition effective reste identique, sans nonce aléatoire ni boucle de reconnexion

#### Scenario: Donnée étrangère ou format ambigu
- **WHEN** la déclaration appartient à une autre commande ou son format ne peut être modifié sans ambiguïté
- **THEN** CAB refuse l’écriture et préserve toutes les données antérieures

#### Scenario: Rafraîchissement non observé
- **WHEN** le marqueur est écrit mais aucun nouveau moteur/catalogue n’est observé
- **THEN** CAB conserve l’attente de reconnexion sans fabriquer de version ni de succès

### Requirement: Reprise graphique autonome après mise à jour CABU
CABU MUST essayer le parcours natif en priorité. Quand un relais de l’instance graphique authentifiée qui a demandé la mise à jour reste en RELOAD_REQUIRED, le superviseur MAY arrêter cette instance, son moteur et les relais identifiés sous le même compte après vérification du mandat et des protections actives. CAB MUST confier la relance au gestionnaire de services du compte d’origine.

#### Scenario: Arrêt d’un processus ciblé
- **WHEN** la mise à jour est vérifiée et le redémarrage de l’instance identifiée est admis
- **THEN** CAB écrit son reçu avant l’effet, envoie SIGTERM via PIDFD, puis SIGKILL sur le même PIDFD uniquement si la sortie n’est pas observée avant le délai

#### Scenario: Résultat d’arrêt ou de reprise incertain
- **WHEN** la sortie ou la relance reste incertaine
- **THEN** CAB conserve le reçu et ne rejoue pas l’effet

#### Scenario: Nouveau frontend actif
- **WHEN** l’ancienne instance a quitté et le compte d’origine a relancé le frontend
- **THEN** CAB attend les heartbeats de relais rattachés au nouveau frontend attestant le moteur et le catalogue de la version cible

### Requirement: Construction et publication natives des artefacts de livraison
CAB MUST construire et publier les artefacts activés dans les parcours CICD et CICDF à l’aide de ses fonctions natives. Il MUST conserver un reçu par format et par forge, et protéger les résultats indéterminés contre le rejeu.

#### Scenario: Construction des formats activés
- **WHEN** le projet active des artefacts Debian ou Docker
- **THEN** CAB construit ces artefacts avec la recette locale et actualise leur inventaire
- **AND THEN** une image Docker reçoit les tags `<ID>:latest` et `<ID>:<VERSION>`

#### Scenario: Publication de la version livrée
- **WHEN** les envois Git et les constructions sont confirmés
- **THEN** CAB appelle la fonction de chaque forge présente dans la livraison pour les seuls formats construits et la version livrée
- **AND THEN** le moteur conserve les réponses incertaines et relit les artefacts confirmés

#### Scenario: Report explicite de publication
- **WHEN** le développeur diffère les publications d’un RUN et d’une version
- **THEN** CAB conserve la décision sur ce seul reçu, avec les étapes de publication comme non exécutées

#### Scenario: Construction CICD à partir de la révision retenue
- **WHEN** un change CICD sur worktree possède un commit qualifié pour la publication
- **THEN** CAB construit les artefacts depuis cet arbre immuable, atteste son identifiant sur le reçu de construction et protège les autres arborescences de travail

### Requirement: Présentation par onglets de l’interface

Interface MUST afficher Blocs, Colonnes, Général, Menus, Résolutions,
Tableaux, Titres et Top barre. Général MUST ouvrir par défaut. Chaque onglet
MUST proposer Mobile, Tablette, HD, Full HD, QHD et 4K au clavier et sur mobile.

#### Scenario: Accès aux réglages historiques
- **WHEN** l’administrateur choisit Full HD
- **THEN** Général présente sa taille de texte et Résolutions ses facteurs Interface et Police
- **AND** le choix est conservé lors d’un changement d’onglet principal.

### Requirement: Réglages de disposition et de navigation

Blocs MUST régler largeur minimale, espacement, nombre maximal par ligne et
empilement. Colonnes MUST régler largeur et espacement latéraux, marges et
empilement. Titres MUST régler taille, graisse, couleur et espacements.
Top barre et Menus MUST régler dimensions, typographie, espacements, couleurs
et indicateurs visuels. Le bandeau MUST proposer un mode de défilement
et les menus MUST distinguer navigation latérale et onglets horizontaux.

#### Scenario: Application d’un réglage de disposition

- **WHEN** l’administrateur règle la largeur latérale ou l’espace d’un titre
- **THEN** les composants concernés appliquent la valeur avec l’échelle responsive de la page.

#### Scenario: Régler l’espace au-dessus du titre

- **WHEN** un réglage d’espace au-dessus du titre est défini pour les pages concernées
- **THEN** le titre concerné MUST appliquer la valeur effective, y compris zéro
- **AND** CAB MUST interpoler l’espace entre deux profils qui définissent une valeur
- **AND** en l’absence de personnalisation, le titre MUST reprendre sa présentation de référence.

### Requirement: Présentation des tableaux administratifs et projets

Les tableaux CAB MUST reprendre les réglages de Binaires pour la typographie,
les hauteurs, marges, séparateurs et couleurs par thème. Les vues adaptatives
MUST conserver l’empilement. Les tableaux MUST afficher au moins trois lignes.
Les tableaux paginés MUST limiter chaque page à dix résultats. Dans le détail
de session, les tableaux du Résumé et des étapes du cycle MUST afficher toutes
leurs lignes sans pagination ni recherche.

#### Scenario: Afficher un résultat court ou vide

- **WHEN** le tableau affiche moins de trois résultats
- **THEN** CAB complète le corps de tableau jusqu’à trois lignes visibles
- **AND** les lignes de complément ne sont pas comptées comme des résultats

#### Scenario: Rechercher et naviguer

- **WHEN** l’utilisateur consulte un tableau paginé
- **THEN** Premier, Précédent, Suivant et Dernier s’affichent sous le tableau
- **AND** le champ de recherche est placé à droite de Dernier
- **AND** une nouvelle recherche filtre les données accessibles avant pagination et revient à la première page

#### Scenario: Retour à la présentation de référence

- **WHEN** aucune personnalisation des tableaux paginés n’est enregistrée
- **THEN** la taille de page est de dix résultats
- **AND** une préférence de taille antérieure supérieure à dix est plafonnée à dix dans la console

#### Scenario: Lire tous les tableaux du cycle dans le détail d’une session

- **WHEN** l’utilisateur consulte le Résumé ou une étape du cycle dans le détail d’une session
- **THEN** chaque tableau affiche toutes les lignes de cycles, d’itérations ou d’actions qui lui appartiennent
- **AND** aucune commande de pagination ni aucun champ de recherche ne s’affiche sous ces tableaux
- **AND** les tableaux des cycles et des étapes de l’accueil projet conservent leurs contrôles

### Requirement: Persistance synchronisée des styles de composants

Les réglages MUST être validés côté serveur, conservés par profil dans
PostgreSQL et diffusés par Electric. La réinitialisation MUST viser le
seul groupe du profil affiché. Les valeurs historiques MUST rester héritées.

#### Scenario: Enregistrement synchronisé
- **WHEN** l’administrateur modifie une valeur en Full HD
- **THEN** les valeurs enregistrées pour les autres profils sont conservées
- **AND** les fenêtres ouvertes recalculent leur rendu selon leur largeur.

#### Scenario: Écran entre deux profils
- **WHEN** la largeur se situe entre deux références
- **THEN** CAB interpole les dimensions définies aux deux bornes et la taille de police de Général
- **AND** les couleurs, seuils, graisses et compteurs utilisent le profil le plus proche.

#### Scenario: Réinitialisation isolée
- **WHEN** l’administrateur réinitialise un onglet pour la 4K
- **THEN** CAB rétablit ses valeurs héritées en 4K et conserve les autres groupes et profils.

### Requirement: Régénération du paquet Debian CAB

La fabrication native d’une recette installant le manifeste du runtime CAB
MUST reconstruire le frontend et générer le code Python et le manifeste dans
un espace neuf, à partir de sources alignées sur la version demandée. La
préparation MUST s’exécuter avec l’identité non privilégiée du projet.

#### Scenario: Ancien répertoire de préparation
- **WHEN** le projet contient un ancien frontend ou runtime préparé
- **THEN** la fabrication régénère ces éléments et écarte leur copie antérieure.

### Requirement: Contrôle Debian CAB avant publication

CAB MUST vérifier la version Debian, la version Python, la version du
manifeste et les empreintes Python, Web et des archives de dépendances dans
le paquet assemblé. La publication MUST vérifier l’artefact transmis avant
toute création de release ou d’asset.

#### Scenario: Paquet avec contenu périmé
- **WHEN** un paquet annonce la version demandée mais contient un manifeste ou un runtime plus ancien
- **THEN** CAB refuse le paquet et la publication de son artefact.

### Requirement: Affichage des références effectives par résolution

Les réglages d’interface MUST présenter les valeurs de référence du profil
sélectionné et indiquer celles calculées automatiquement. Le rendu 4K MUST
rester la référence. Les réglages enregistrés MUST garder leur priorité.

#### Scenario: Valeur de référence responsive
- **WHEN** un administrateur consulte une résolution sans personnalisation
- **THEN** le formulaire affiche la valeur fixe appliquée ou indique un calcul automatique
- **AND** le navigateur conserve le rendu existant sans persister une valeur du catalogue.

### Requirement: Annulation vérifiée d’un RUN direct remplacé

CAB MUST refuser un deuxième RUN direct actif pour le même acteur, SID,
projet et change. Une admission de remplacement MUST annuler le premier
dans la même transaction si son absence d’exécution métier est prouvée.
CAB MUST conserver un reçu lié au successeur et archiver le cadrage annulé
jusqu’au retrait autorisé.

#### Scenario: Remplacement d’un cadrage sans exécution
- **WHEN** un nouveau cadrage autorisé désigne son prédécesseur sans activité
- **THEN** CAB archive son annulation et admet le successeur en une transaction.

#### Scenario: Reprendre une copie Git intacte après remplacement au prévol

- **GIVEN** un RUN direct annulé avant exécution au prévol possède une copie Git privée intacte
- **WHEN** son successeur explicitement lié prépare son worktree
- **THEN** CAB MUST vérifier les preuves d’annulation et de liaison, l’identité et le commit de référence de la copie Git, sa propreté et l’absence de bail, de partage ou d’effet protégé
- **AND** CAB MUST transférer la propriété en une transaction, conserver les octets et le reçu d’annulation et rendre la même copie lors d’une demande répétée
- **AND** CAB MUST refuser un transfert divergent ou non attesté et conserver la protection de la copie et des RUN

#### Scenario: Historique du successeur livré
- **WHEN** une régularisation autorisée désigne le successeur clôturé et livré
- **THEN** CAB vérifie son archive et relie l’annulation du premier cadrage au successeur.

#### Scenario: Retrait automatique du RUN arrêté au prévol
- **GIVEN** un RUN direct resté au prévol sans écriture métier, opération ni effet Git émis
- **WHEN** son successeur explicitement lié est clôturé et sa livraison attestée
- **THEN** CAB MUST retirer le RUN initial et ses ressources privées admissibles en conservant le SID partagé, les preuves du successeur et le reçu du retrait
- **AND** CAB MUST différer le retrait tant qu’un état divergent, un bail ou un effet non réconcilié protège le RUN initial
- **AND** CAB MUST pouvoir reprendre le même retrait après une interruption sans supprimer un autre RUN

#### Scenario: Clôturer un cadrage remplacé après une qualification locale

- **WHEN** le propriétaire désigne un RUN direct mis en pause avant implémentation et un successeur clos et qualifié sur le même projet et SID natif
- **THEN** CAB MUST accepter un successeur sans livraison si ses critères et ses chemins couvrent le cadrage d’origine
- **AND** CAB MUST vérifier l’absence de travail métier ou d’effet non réconcilié du prédécesseur et enregistrer un reçu de remplacement lié au successeur
- **AND** CAB MUST conserver le RUN initial, les étapes effectivement validées, les mesures et les reçus, même si les identifiants de change diffèrent
- **AND** une demande identique MUST retrouver son reçu et un aperçu devenu divergent MUST être refusé.

### Requirement: Routage des RUN directs concurrents du même SID

Un connecteur Codex MUST accueillir plusieurs RUN directs identifiés par
le même journal natif vérifié. Le routage Git et livraison MUST valider le
couple projet/RUN à l’admission et refuser une cible implicite ambiguë.

#### Scenario: Travaux concurrents
- **WHEN** deux RUN directs distincts sont rattachés au même journal
- **THEN** leurs opérations et reçus restent corrélés à la cible vérifiée
- **AND** la liaison du premier reste utilisable pendant le travail du second.

### Requirement: États de session anglais et concis

Les états et protections visibles dans Sessions, Archives et le détail RUN
MUST employer des libellés anglais courts. L’annulation avant exécution MUST
afficher le lien vers le RUN de remplacement.

#### Scenario: Cadrage annulé
- **WHEN** l’utilisateur consulte un cadrage annulé dans les archives
- **THEN** CAB présente Cancelled before start et le lien du successeur.

#### Scenario: Change clôturé par un RUN de reprise
- **WHEN** le propriétaire ou l’administrateur relie un RUN bloqué à une reprise livrée, clôturée sur preuves et associée au même projet, change et SID
- **THEN** la ligne Sessions et le détail du RUN bloqué indiquent que le change est clôturé et donnent accès au RUN de reprise
- **AND** l’état, le reçu et les preuves du blocage sont conservés.

#### Scenario: Liaison automatique lors de la clôture
- **WHEN** CAB scelle une reprise directe livrée et trouve un seul RUN bloqué antérieur encore sans lien pour le même acteur, projet, change et SID
- **THEN** CAB vérifie les reçus et enregistre le lien vers la reprise lors du scellement, sans appel de l’agent.

#### Scenario: Liaison ambiguë ou déjà établie
- **WHEN** plusieurs blocages antérieurs sans lien correspondent à la même reprise, ou un lien vers cette reprise existe déjà
- **THEN** CAB conserve les liens et les reçus existants et n’ajoute aucune association automatique.

### Requirement: Index de session dans un répertoire de groupe projet

CAB MUST reconnaître le répertoire d’index partagé avec le groupe du projet
lorsque le propriétaire concorde, que le groupe correspond aussi à celui du
répertoire Git et que les autres comptes n’ont aucun droit. CAB MUST préserver
les modes existants et les vérifications de l’index, de sa référence et du reçu.

#### Scenario: Répertoire d’index partagé par le groupe déclaré
- **WHEN** un projet utilise un répertoire d’index en mode 2770 pour son groupe
- **THEN** CAB accepte le répertoire sans modifier son mode.

#### Scenario: Groupe étranger ou accès aux autres comptes
- **WHEN** le répertoire autorise les autres comptes ou donne accès à un groupe étranger
- **THEN** CAB conserve son refus.

### Requirement: Extension autorisée du cadrage direct

Le propriétaire d’un RUN direct MUST pouvoir consigner l’autorisation explicite
du développeur pour ajouter des fichiers exacts via une exception de cadrage et
le connecteur rattaché. CAB MUST journaliser la décision et préserver les contrôles
de chemin, les réservations et les effets en cours. En piloté, le codeur MUST
passer par l’orchestrateur désigné.

#### Scenario: Autorisation donnée dans une session directe en cours
- **WHEN** le propriétaire rattaché enregistre une autorisation pour des fichiers du projet sur une exception ouverte
- **THEN** CAB étend le cadrage du même RUN sans modifier les fichiers ni leur réservation.

#### Scenario: Demande d’un autre acteur ou d’un codeur piloté
- **WHEN** l’auteur de l’appel direct ne possède pas le RUN direct rattaché
- **THEN** CAB refuse l’extension.

### Requirement: Politique de version de projet

CAB MUST définir `PROJECT_VERSION_POLICY` de 1 à 7 dans `project.env`, source
de vérité, et projeter cette valeur dans PostgreSQL. Pour un champ absent,
CAB MUST déduire le nombre de composantes de la version valide ou utiliser 3
lorsqu’aucune version n’existe. Une incohérence MUST être visible. CAB MUST
calculer la candidate en ajoutant une unité à la position choisie et en
remettant à zéro toutes les composantes à droite de cette position.

#### Scenario: Projet existant
- **WHEN** CAB observe une version 3.8.4.2 avec une politique absente
- **THEN** CAB écrit la politique 4 et la projette dans PostgreSQL.

#### Scenario: Incrément suivi d’une composante
- **WHEN** la deuxième composante de 2.9.4.7 est sélectionnée
- **THEN** CAB propose 2.10.0.0 sans mutation du projet.

#### Scenario: Choix de la composante
- **WHEN** le codeur consulte la politique avant de sélectionner une composante
- **THEN** CAB expose les composantes suivantes dans cet ordre :

| Politique | Composantes dans l’ordre |
| --- | --- |
| 1 | Version du projet, modifications comprises |
| 2 | Version du projet, modification de toute nature |
| 3 | Version du projet, ajout ou modification de fonctionnalité, correctif |
| 4 | Version du projet, ajout de fonctionnalité, modification de fonctionnalité, correctif |
| 5 | Majeure, mineure, ajout de fonctionnalité, modification de fonctionnalité, correctif |
| 6 | Majeure, mineure, ajout de fonctionnalité, modification majeure de fonctionnalité, modification mineure de fonctionnalité, correctif |
| 7 | Majeure, mineure, ajout de fonctionnalité, modification majeure de fonctionnalité, modification mineure de fonctionnalité, correctif majeur, correctif mineur |

### Requirement: Ordre des versions numériques

CAB MUST comparer d’abord le nombre de composantes des versions numériques.
À nombre égal, CAB MUST comparer leurs composantes numériquement de gauche à
droite. La conversion de format confirmée est une opération distincte de
l’admission d’une nouvelle version de livraison.

#### Scenario: Passage de trois à quatre composantes
- **WHEN** CAB compare 0.3.8.0 et 4.0.0
- **THEN** CAB classe 0.3.8.0 au-dessus de 4.0.0.

### Requirement: Changement de format dans Overview

CAB MUST prévisualiser dans Overview la conversion de la version courante et de
tous les tags locaux au format d’origine, en ajoutant les zéros ou en retirant
les composantes du côté choisi. Après confirmation, CAB MUST conserver les
objets référencés et les tags hors conversion. Une collision ou un aperçu
périmé MUST empêcher l’application. Un reçu MUST permettre la réconciliation
sans rejeu. L’opération MUST NOT publier de références distantes.

#### Scenario: Collision après réduction
- **WHEN** deux tags atteignent le même nom cible
- **THEN** CAB signale la collision sans mutation.

#### Scenario: Conversion des références locales
- **WHEN** un aperçu valide est confirmé pour un dépôt local
- **THEN** CAB convertit les références concernées dans une transaction Git en conservant leur objet exact, y compris l’objet d’un tag annoté
- **AND** CAB vérifie la concordance entre les références, le fichier et sa projection avant de conclure le reçu.

#### Scenario: Interruption après la transaction Git
- **WHEN** CAB retrouve le Git cible et le fichier initial exact sur le reçu de conversion
- **THEN** CAB peut terminer le fichier et sa projection sans réémettre la transaction Git.

### Requirement: Accusé de lecture du skill Version

CAB MUST imposer la lecture du skill Version au codeur en direct et à
l’orchestrateur en piloté après création ou rattachement de la spécification.
L’accusé MUST être authentifié, associé au RUN et identifier la spécification
et la révision du skill. CAB MUST refuser la proposition de version avant
l’accusé admissible.

#### Scenario: Spécification absente puis créée
- **WHEN** la spécification devient disponible pour le RUN
- **THEN** CAB demande l’accusé au rôle applicable avant toute proposition.

### Requirement: Itérations et durées par change

CAB MUST conserver les étapes sous le change et conserver chaque itération
lors d’une reprise. Il MUST calculer automatiquement les bornes, durées,
compteurs et cumuls à partir de ses propres observations. Une donnée non
mesurée MUST rester indisponible. Une description fournie par un agent MUST
rester distincte des mesures et preuves CAB. Overview MUST exposer les
itérations, le cumul par étape et celui du change.

#### Scenario: Change repris sur un autre RUN
- **WHEN** CAB observe un nouveau passage d’une étape déjà parcourue
- **THEN** CAB conserve le premier passage, ajoute une itération et augmente le cumul des durées mesurées.

#### Scenario: Déclaration répétée
- **WHEN** CAB reçoit deux fois la même transition
- **THEN** l’itération et la durée ne sont comptées qu’une fois.

### Requirement: Reprise CICDF après évolution des statistiques dans l’index partagé

CAB MUST permettre la reprise administrative du même CICDF lorsque le commit
a échoué avant les références par conflit d’index partagé. CAB MUST préserver
l’arbre de code et le plan d’origine. La reprise MUST comparer les entrées
modifiées de l’index partagé aux preuves CAB et refuser toute divergence de code.

#### Scenario: Rapports de statistiques indexés par CAB
- **WHEN** seules des entrées de rapports gérés par CAB ont changé, leur empreinte est attestée et le code de l’arbre figé concorde
- **THEN** CAB revérifie la comparaison sous verrou, poursuit le commit de la même livraison et conserve l’effet original
- **AND** CAB ne rejoue ni la version ni sa projection.

#### Scenario: Écart de code, preuve de statistiques absente ou effet incertain
- **WHEN** du code diffère, une preuve de rapport est absente ou une opération reste indécise
- **THEN** CAB refuse la reprise sans modifier les références ou les preuves historiques.

### Requirement: Libération administrative d'une réservation Git précise

CAB MUST permettre à son administrateur système local de libérer une réservation Git active unique, sur autorisation explicite du développeur. L’opération MUST vérifier le projet, le RUN, le SID, la génération, l’index, l’identifiant de réservation, le chemin et la concordance des octets du fichier avec sa version indexée. CAB MUST refuser les effets incertains et vérifier l’empreinte de l’index ainsi que sa référence de conservation sous le verrou Git.

#### Scenario: Libération d'un chemin parmi douze

- **WHEN** l’administrateur soumet la réservation exacte et que l’inspection est toujours valable
- **THEN** CAB libère seulement ce chemin, conserve les onze autres réservations, le fichier et l’index, et enregistre un reçu durable

#### Scenario: Divergence ou effet incertain

- **WHEN** l’identité, l’index ou le fichier diverge, ou qu’un effet est incertain
- **THEN** CAB refuse la libération sans changer les réservations

#### Scenario: Réponse interrompue

- **WHEN** l’administrateur relit l’identifiant d’une libération enregistrée
- **THEN** CAB retourne le même reçu sans nouvelle mutation

### Requirement: Réconciliation du périphérique du journal natif
CAB MUST permettre la réconciliation du numéro de périphérique dans le RUN actif existant en conservant le SID, la génération, l’ancienne identité du journal et les preuves. CAB MUST vérifier le chemin, le propriétaire, l’inode, l’en-tête et l’index natif. CAB MUST NOT résoudre une opération incertaine par ce parcours.

#### Scenario: Journal du même RUN après redémarrage
- **WHEN** l’administrateur réconcilie le périphérique du journal indexé d’un RUN en finalisation
- **THEN** CAB enregistre l’identité actuelle et conserve l’état et les preuves du RUN

#### Scenario: Journal différent
- **WHEN** le chemin, le propriétaire ou l’inode diffère
- **THEN** CAB refuse la réconciliation de périphérique

### Requirement: Réservation directe d’un fichier préexistant cadré
Le propriétaire d’un RUN direct MUST pouvoir réserver un fichier modifié du périmètre déclaré sans accord administratif ni reçu d’admission séparé. CAB MUST tracer la réservation et respecter les réservations actives des autres sessions. En piloté, l’orchestrateur conserve son autorité.

#### Scenario: Fichier modifié déjà dans le cadre
- **WHEN** le propriétaire d’un RUN direct réserve un fichier préexistant cadré sans réservation étrangère
- **THEN** CAB admet le fichier et conserve la baseline

#### Scenario: Fichier détenu par une autre session
- **WHEN** une autre session détient déjà une réservation sur le chemin
- **THEN** CAB refuse la réservation concurrente

### Requirement: Réconciliation d'un contrôle OpenSpec hôte arrêté

CAB MUST permettre à l’administrateur autorisé de réconcilier un contrôle OpenSpec hôte sans résultat après vérification de son reçu, de son autorisation et de l’arrêt de son groupe de processus.

#### Scenario: Arrêt prouvé et résultat absent

- **WHEN** l’administrateur présente le reçu exact et que le contrôle hôte est arrêté
- **THEN** CAB conserve le reçu et libère uniquement ses baux, sans reconstruire un résultat ni relancer le contrôle

#### Scenario: Producteur encore actif

- **WHEN** le processus ou son groupe est actif ou que les preuves divergent
- **THEN** CAB refuse la réconciliation

### Requirement: Retrait d'une livraison avant effet Git

CAB MUST permettre une clôture SCM locale lorsqu’un développeur retire son autorisation de publication avant tout effet Git de livraison. CAB MUST conserver les contrôles, les preuves et l’historique de la politique.

#### Scenario: Retrait d'un mandat de publication

- **WHEN** le développeur autorise la clôture locale d’un RUN direct dont l’index est libéré sans livraison engagée
- **THEN** CAB remplace le mandat de publication par un mandat local et vérifie les autres critères

#### Scenario: Clôture locale suspendue avant l'indexation

- **WHEN** la clôture d’un RUN direct a été suspendue faute d’accès au producteur de statistiques avant tout effet Git terminal
- **THEN** CAB peut revenir à la préparation de l’index et attend sa libération avant la clôture locale

### Requirement: Confirmation de suppression sans preuve de clôture
CAB MUST proposer une troisième confirmation décochée par défaut si seule
la preuve de clôture manque pour une session de codage directe ou pilotée.
Cette confirmation MUST lever le seul contrôle de clôture. CAB MUST vérifier
de nouveau l’aperçu sous verrou et inscrire la dérogation dans le reçu.

#### Scenario: Suppression sans preuve de clôture
- **WHEN** seule la preuve de clôture manque et que l’utilisateur confirme la suppression sans preuve, l’irréversibilité et les éventuels liens partagés sur un aperçu courant
- **THEN** CAB supprime les données propres du RUN et indique dans le reçu que la preuve de clôture a été écartée

#### Scenario: Protection en cours de suppression
- **WHEN** un effet, bail, reçu, incident ou lien partagé protège le RUN, ou que l’aperçu a changé
- **THEN** CAB refuse la suppression, y compris avec la confirmation sans preuve de clôture

### Requirement: Suppression des itérations propres à une session
CAB MUST supprimer les cycles, passages d’étape et mesures de tokens propres
au RUN dans la même transaction et recalculer les agrégats des passages
conservés. La source d’import utilisée pour dédupliquer les importations
MUST être conservée.

#### Scenario: Nettoyage des données propres
- **WHEN** CAB supprime un RUN dont les passages et cycles lui sont propres
- **THEN** ses passages, cycles et mesures de tokens disparaissent, et les agrégats ne comptent plus que les passages conservés

#### Scenario: Mesure ou passage encore référencé
- **WHEN** un passage ou une mesure d’un autre RUN référence un passage ou un cycle de la session à supprimer
- **THEN** CAB refuse la suppression et restitue le motif à l’utilisateur

### Requirement: Administration des agents et des clés API

CAB SHALL proposer les rappels existants sous les blocs d’agents de /administration/agents et conserver leur configuration. La navigation Agents SHALL donner accès à l’accueil, aux clés API, aux fournisseurs et aux modèles.

#### Scenario: Ajouter et retirer une clé

- **WHEN** un administrateur sélectionne un fournisseur enregistré et valide une clé saisie dans le panneau d’ajout
- **THEN** CAB persiste la clé avec le même chiffrement TPM que les jetons de forge
- **AND** la liste, la projection Electric et les réponses de lecture ordinaires ne retournent ni la clé ni son texte chiffré
- **AND** les quotas et crédits inconnus sont affichés sans valeur numérique et la clé peut être supprimée par sa corbeille

#### Scenario: Consulter une clé enregistrée dans sa fenêtre d’édition

- **WHEN** un administrateur ouvre l’édition d’une clé depuis la colonne Actions
- **THEN** la fenêtre indique le fournisseur et le champ commence masqué, sans charger le secret
- **AND** le bouton œil demande le secret de cette clé à la lecture individuelle réservée aux administrateurs et sans mise en cache
- **AND** un second clic masque le champ et la fermeture de la fenêtre efface son contenu de l’interface

#### Scenario: Remplacer une clé enregistrée

- **WHEN** un administrateur enregistre une nouvelle valeur dans la fenêtre d’édition d’une clé
- **THEN** CAB chiffre la valeur avec le TPM et remplace le secret en conservant l’identifiant et le fournisseur
- **AND** CAB remet la clé en attente de vérification en réinitialisant les résultats propres à l’ancienne valeur
- **AND** un contrôle déjà lancé sur l’ancienne valeur ne peut plus publier son résultat

#### Scenario: Refuser l’accès à une clé enregistrée

- **WHEN** un utilisateur sans droits administrateur demande la lecture individuelle ou le remplacement
- **THEN** CAB refuse l’opération sans révéler le secret

### Requirement: Catalogues des fournisseurs et enrichissement des modèles

CAB SHALL stocker les fournisseurs et leurs modèles dans PostgreSQL. CAB SHALL valider les listes facultatives de modèles, importer les formats OpenCode Go et OpenRouter et actualiser quotidiennement chaque source à un horaire aléatoire. Les tableaux SHALL être alimentés par une projection PostgreSQL synchronisée par Electric.

#### Scenario: Importer et compléter un catalogue

- **WHEN** l’URL de liste d’un fournisseur répond avec un catalogue valide
- **THEN** CAB enregistre les modèles liés à ce fournisseur avec leurs données communes et leurs métadonnées d’origine
- **AND** CAB récupère au moins quotidiennement la source de complétion configurée et l’utilise pour compléter les champs manquants des modèles identifiés en conservant le document dans un fichier privé et en préservant les valeurs du fournisseur

#### Scenario: Échec de récupération

- **WHEN** une liste devient indisponible ou invalide
- **THEN** CAB conserve les derniers modèles valides

#### Scenario: Vérifier les empreintes avant réajustement

- **WHEN** le worker vérifie les catalogues ou reçoit un fichier validé
- **THEN** CAB compare d’abord les empreintes des fichiers locaux de tous les catalogues, dont la source de complétion, aux empreintes PostgreSQL
- **AND** seuls les changements d’empreinte validés déclenchent un réajustement des modèles
- **AND** une source configurée dont le fichier manque fait l’objet d’une tentative dès sa détection
- **AND** les téléchargements, vérifications et ajustements s’exécutent hors de la requête de lecture Web

#### Scenario: Administrer les fichiers

- **WHEN** un administrateur consulte un fournisseur ou le catalogue de complétion
- **THEN** CAB expose l’horodatage et la présence et validité du fichier, ainsi qu’une action de rafraîchissement qui indique l’activité
- **AND** un fichier présent et valide peut être consulté dans un Overview administrateur
- **AND** le fournisseur peut être édité et le bloc de complétion permet de configurer l’URL, avec https://models.dev/api.json par défaut

#### Scenario: Consulter les blocs Agents

- **WHEN** un administrateur ouvre la page Agents ou Administration → Agents
- **THEN** le témoin MCP et son information apparaissent sous le nom et la version de l’agent
- **AND** l’administration présente les réglages des rappels et de la complétion dans des blocs adaptés à la largeur disponible

### Requirement: Navigation dans les catalogues des agents

Les tableaux Clés API, Fournisseurs et Modèles SHALL proposer une recherche instantanée, un tri ascendant ou descendant sur chaque colonne de données dans les vues qui autorisent le tri manuel et une navigation par page de dix lignes au plus.

#### Scenario: Rechercher et trier avant pagination

- **WHEN** l’administrateur recherche une entrée ou choisit un tri
- **THEN** CAB applique l’opération à l’ensemble des résultats de la vue et repart de la première page
- **AND** le champ de recherche se trouve en bas du tableau, à droite de Dernier

#### Scenario: Supprimer un fournisseur

- **WHEN** l’administrateur confirme la suppression d’un fournisseur sans clé API liée
- **THEN** CAB retire le fournisseur et ses modèles
- **AND** en présence d’une clé liée, CAB refuse la suppression et laisse la clé disponible pour une suppression individuelle

#### Scenario: Ouvrir le tableau des modèles

- **WHEN** l’administrateur ouvre l’onglet Tous
- **THEN** le tableau affiche les colonnes Modèles et Fournisseurs, avec davantage de largeur pour Fournisseurs
- **AND** le tri initial se fait par coût d’entrée croissant, avec les prix nuls en premier et les prix inconnus en dernier
- **AND** le tri manuel reste disponible dans Tous

### Requirement: Onglets de politiques de modèles

CAB SHALL offrir un premier onglet Tous et permettre de créer, éditer et supprimer des onglets nommés persistés dans PostgreSQL. Les actions Éditer et Supprimer SHALL apparaître après Dernier pour la politique sélectionnée.

#### Scenario: Appliquer une politique

- **WHEN** une politique est ouverte
- **THEN** ses réglages Free et Payant s’appliquent indépendamment, Free couvrant le marqueur free ou deux tarifs de base connus et nuls
- **AND** les seuils de contexte et de sortie utilisent les crans convenus, avec 0, 500000, 1000000 et 1048576 ainsi que respectivement 262144 et 64000
- **AND** les minima et maxima de coût de base et de lecture et d’écriture du cache sont appliqués de manière inclusive
- **AND** zéro désactive une borne et une métrique inconnue est écartée pour une borne active

#### Scenario: Exclure des modèles par nom

- **WHEN** une politique contient un Filtre de modèles composé de termes séparés par des points-virgules
- **THEN** CAB exclut de cette politique tout modèle dont le nom affiché contient au moins un terme non vide, sans distinction de casse ni d’accents
- **AND** l’onglet Tous conserve le catalogue global

#### Scenario: Afficher des tarifs de cache

- **WHEN** la source ou l’enrichissement existant fournit un prix de cache
- **THEN** CAB affiche les coûts de lecture et d’écriture par million de tokens, avec la durée d’écriture la plus courte lorsqu’il existe plusieurs durées tarifées
- **AND** un tarif inconnu est affiché sans valeur numérique

#### Scenario: Trier un onglet de politique

- **WHEN** l’administrateur enregistre les réglages du bloc Triage
- **THEN** la politique conserve le tri ascendant ou descendant selon le coût d’entrée, de sortie, de lecture du cache ou d’écriture du cache
- **AND** le coût d’entrée croissant constitue le réglage par défaut des politiques nouvelles et existantes
- **AND** le tableau de la politique utilise ce tri sans contrôle de tri manuel et numérote les résultats à partir de 1, en continu sur les pages

#### Scenario: Éditer une politique

- **WHEN** l’Overview est affiché sur un écran suffisamment large
- **THEN** le nom et le filtre, les seuils de contexte et de sortie, puis les blocs Modèles à inclure et Triage s’affichent en paires sur trois lignes

#### Scenario: Sélectionner les fournisseurs d’une politique

- **WHEN** l’administrateur crée ou édite une politique
- **THEN** CAB propose un champ ouvrant à choix multiples alimenté par la table des fournisseurs, dans un bloc distinct sous Modèles à inclure
- **AND** par défaut tous les fournisseurs actuels et futurs sont inclus
- **AND** une sélection personnalisée persiste et limite les modèles aux fournisseurs choisis
- **AND** une sélection vide inclut tous les fournisseurs, même pour un tableau vide enregistré par une version antérieure

#### Scenario: Disposer les contrôles d’inclusion

- **WHEN** l’Overview de politique est ouvert
- **THEN** Free et Payant apparaissent sur la même ligne et le champ Fournisseurs est placé dans un bloc séparé en dessous
- **AND** le dialogue exploite davantage de hauteur disponible et les espacements des labels du nom, du filtre et des seuils sont alignés sur le formulaire de tri

#### Scenario: Présenter les contrôles du filtre et du tri

- **WHEN** l’administrateur ouvre l’Overview de politique
- **THEN** le libellé Filtre de modèles (Séparé par des ;) indique le séparateur
- **AND** dans Triage, chaque libellé occupe la même ligne que son sélecteur à choix unique

### Requirement: Diagnostic de transport de l’authentification des forges

CAB MUST afficher les étapes et les causes identifiables des erreurs de transport lors de l’authentification GitLab, GitHub et Forgejo. Les messages MUST exclure les jetons, en-têtes, corps HTTP et détails bruts des exceptions. CAB MUST conserver un résultat indéterminé sans preuve d’authentification ou de refus.

#### Scenario: Connexion interrompue avant TLS

- **WHEN** la résolution DNS échoue ou que la connexion TCP expire
- **THEN** la console distingue les deux causes et conserve un résultat indéterminé.

#### Scenario: Erreur après ouverture de la connexion

- **WHEN** la négociation TLS échoue ou que la forge tarde à répondre après TLS
- **THEN** la console indique l’étape TLS ou HTTP et la cause observable sans exposer de secret.

#### Scenario: Réponse de la forge

- **WHEN** la forge répond à la consultation du profil ou du dépôt
- **THEN** la console indique le statut HTTP et CAB applique les règles d’authentification existantes.

#### Scenario: Vérification TLS GitLab explicitement désactivée

- **WHEN** un projet GitLab contient un ancien réglage TLS à `0`, `false` ou `no`
- **THEN** CAB accepte tout certificat sur les requêtes HTTPS d’authentification GitLab, y compris la vérification du dépôt, et la console signale que le certificat du serveur n’est pas vérifié.

#### Scenario: Changement de la politique TLS GitLab

- **WHEN** CAB compare les paramètres à un résultat GitLab antérieur à la politique TLS commune
- **THEN** CAB invalide les résultats issus de l’ancienne politique avec vérification du certificat.

#### Scenario: Certificat TLS de la forge Forgejo

- **WHEN** CAB authentifie le profil ou vérifie le dépôt Forgejo par HTTPS
- **THEN** CAB accepte tout certificat, quelle que soit la valeur de `REMOTE_FORGEJO_SSL_VERIFY`, et la console signale que le certificat du serveur n’est pas vérifié.

#### Scenario: Résultat Forgejo associé à la politique TLS

- **WHEN** CAB compare les paramètres à un résultat d’authentification Forgejo mémorisé
- **THEN** CAB invalide les résultats issus de l’ancienne politique avec vérification du certificat et conserve l’état si seule la valeur de l’ancien réglage a changé.

### Requirement: Reprise du slot de réplication Electric pendant les mises à jour Debian

CAB SHALL configurer les messages PostgreSQL en locale C pour `cab` dans la base CAB lors de l’amorçage et avant le redémarrage après mise à niveau Debian. CAB SHALL examiner le slot Electric existant avant le redémarrage et préserver le stockage des abonnements sans suppression automatique pour résoudre une collision.

#### Scenario: Slot persistant valide avant redémarrage
- **WHEN** une mise à niveau Debian redémarre Electric avec son slot persistant valide dans une base PostgreSQL localisée
- **THEN** Electric reprend le slot et l’abonnement reçoit les changements conservés pendant l’arrêt
- **AND** CAB redevient READY et la configuration Debian se termine

#### Scenario: Slot absent
- **WHEN** le slot Electric est absent au redémarrage après la mise à niveau
- **THEN** Electric crée le slot et resynchronise les abonnements dont la position n’est plus valide
- **AND** CAB redevient READY et la configuration Debian se termine

#### Scenario: Slot incompatible ou invalidé
- **WHEN** le slot de même nom est incompatible avec Electric ou invalidé
- **THEN** CAB bloque la finalisation avec un diagnostic et préserve le slot et le stockage pour examen

### Requirement: Politique TLS des connexions CAB aux forges configurées

CAB MUST accepter tout certificat TLS lors de ses connexions HTTPS directes à GitLab, GitHub et Forgejo. CAB MUST ignorer les anciennes affectations `REMOTE_<FORGE>_SSL_VERIFY`, les exclure de la projection et les retirer du formulaire. Les connexions du démon Docker, le stockage externe et le téléchargement système CABU restent soumis à leurs politiques TLS propres.

#### Scenario: Opérations sur une forge configurée

- **WHEN** CAB vérifie l’authentification, lit le dépôt ou ses commits, prépare ou réalise un envoi Git, une synchronisation ou une publication de projet
- **THEN** CAB applique la même politique TLS aux requêtes API et Git. Les contrôles de destination, d’autorisation, d’intégrité et de références distantes restent actifs.

#### Scenario: Ancienne variable dans un projet

- **WHEN** un projet contient un ancien réglage de vérification TLS
- **THEN** sa valeur ne change ni le transport, ni le résultat mémorisé, et CAB conserve la ligne existante du fichier.

#### Scenario: Diagnostic de transport

- **WHEN** la console décrit le transport de la forge configurée
- **THEN** elle indique que le certificat du serveur n’est pas vérifié.

### Requirement: Réconciliation des résultats incertains sur une forge

CAB MUST permettre à un administrateur de vérifier les références d’un envoi ou d’une synchronisation incertaine. Cette vérification MUST lire la forge sans envoyer ni rejouer l’opération. CAB MUST conserver le reçu initial et consigner la preuve de réconciliation.

#### Scenario: Références cibles confirmées

- **WHEN** l’administrateur vérifie un résultat `UNKNOWN` et que la branche distante et, pour une synchronisation, tous les tags correspondent exactement à la cible du reçu
- **THEN** CAB enregistre l’état cible observé et autorise un nouvel aperçu sur cette forge.

#### Scenario: Protection maintenue

- **WHEN** la lecture est impossible, l’opération est encore `RUNNING`, ou la configuration ou le reçu change
- **THEN** CAB conserve la protection de l’opération et indique la raison dans la fenêtre.

#### Scenario: Action explicite dans l’Overview

- **WHEN** un résultat incertain bloque les actions Envoyer ou Synchroniser
- **THEN** la fenêtre propose « Vérifier l’envoi précédent » et affiche le résultat sans lancer un nouvel envoi ni un nouvel aperçu.

#### Scenario: Clôture explicite malgré une divergence

- **WHEN** les références distantes divergent et que l’administrateur confirme la clôture sur une observation encore valide
- **THEN** CAB relit les références et, si le reçu, la configuration et l’état distant correspondent toujours à l’observation confirmée, conserve le reçu `UNKNOWN` dans l’historique et clôt la tentative sans en confirmer le résultat ni modifier la forge.
- **AND** CAB permet de préparer un nouvel aperçu de synchronisation à partir de l’état distant courant. La confirmation de ce nouvel aperçu applique les protections de branche et de tags existantes.

### Requirement: Sens de synchronisation des forges

CAB MUST demander le dépôt source dans la fenêtre Synchroniser de GitLab, GitHub et Forgejo. L’aperçu MUST présenter la branche source et la branche destinataire ainsi que les tags créés, déplacés ou supprimés. L’alignement MUST exiger une confirmation sur un aperçu encore valable.

#### Scenario: Git local vers la forge

- **WHEN** l’administrateur sélectionne le dépôt local puis confirme l’aperçu
- **THEN** CAB applique la synchronisation existante de la branche distante configurée et des tags de la forge.

#### Scenario: Forge vers Git local

- **WHEN** l’administrateur sélectionne la forge et confirme un aperçu encore valide
- **THEN** CAB aligne la branche locale courante et ses tags sur la branche configurée et les tags distants. Les autres branches locales et la forge restent intactes.

#### Scenario: Protection du dépôt local

- **WHEN** le dépôt local est modifié ou une opération Git est en cours, ou lorsque le reçu, la configuration ou les références changent
- **THEN** CAB refuse la synchronisation inverse ou protège son résultat incertain si l’alignement a déjà commencé.

### Requirement: Message automatique du premier commit du projet

Dans le formulaire de commit local, CAB MUST préremplir « Message du commit »
avec « Initialisation du projet » pour un projet sans dépôt Git ou dont le
dépôt ne possède aucun historique de commit accessible par ses références.
Le champ MUST rester éditable. Si le message transmis est vide, CAB MUST
choisir le défaut selon l’historique observé à la création du commit local.

#### Scenario: Premier commit du projet

- **WHEN** le projet n’a pas de dépôt Git ou possède un dépôt Git sans historique de commit
- **THEN** CAB propose « Initialisation du projet » et utilise ce texte si aucun message n’est fourni.

#### Scenario: Commit suivant

- **WHEN** le dépôt possède déjà un historique de commit et que le message transmis est vide
- **THEN** CAB utilise « Mise à jour du projet », y compris lorsque la branche courante est neuve.

#### Scenario: Message personnalisé

- **WHEN** le développeur fournit un message explicite pour un commit local
- **THEN** CAB utilise ce message.

### Requirement: Diagnostic des refus de transfert Git

CAB MUST distinguer un refus prouvé d'un résultat incertain pour les envois manuels et les synchronisations atomiques vers Forgejo, GitHub et GitLab. CAB MUST conserver un motif filtré et maintenir la protection tant que le résultat du transfert reste incertain.

#### Scenario: Refus confirmé de toutes les références

- **WHEN** le résultat Git identifie toutes les références du transfert comme inchangées ou refusées et que la relecture confirme leur état initial
- **THEN** CAB conserve le refus et rend possible la préparation explicite d'un nouvel aperçu

#### Scenario: Observation insuffisante

- **WHEN** le résultat Git est incomplet, le transport a échoué ou les références relues diffèrent de leur état initial
- **THEN** CAB conserve la protection et propose la réconciliation existante

### Requirement: Dimensions stables du centre de notifications

Le centre de notifications MUST conserver la même taille pour une même
fenêtre de navigateur. Le contenu MUST défiler à l’intérieur lorsque sa
hauteur dépasse l’espace disponible.

#### Scenario: Navigation entre des contenus de longueur différente

- **WHEN** l’administrateur ouvre le centre ou passe à une autre notification
- **THEN** les dimensions de la popup restent identiques à fenêtre constante
- **AND** les commandes restent visibles lorsque le contenu défile
- **AND** cette taille s’applique aussi au chargement et à l’état vide

### Requirement: Purge globale des messages de notification

Le centre MUST afficher **Effacer les messages** immédiatement après la
flèche suivante. Son action MUST être autorisée aux seuls administrateurs et
supprimer les messages de `cab_notifications` pour tous les projets et pour
CAB. Les questions et les reçus existants MUST être conservés.

#### Scenario: Purge depuis le centre

- **WHEN** un administrateur active **Effacer les messages**
- **THEN** tous les messages présents à la sélection de purge sont supprimés
- **AND** l’aperçu retire les messages purgés et ceux déjà lus
- **AND** les questions restent disponibles
- **AND** les autres consommateurs reçoivent les suppressions par Electric

#### Scenario: Republication d’un message purgé

- **WHEN** un producteur republie un message purgé sous la même identité
- **THEN** CAB retourne le reçu `CLEARED` et conserve l’état de la table

### Requirement: Republication et rétention des artefacts de forge

CAB MUST permettre de republier un artefact Docker ou Debian sous un tag de version déjà présent sur la forge et MUST conserver le tag Git existant. Cette règle s’applique aux publications manuelles et aux publications natives de livraison.

#### Scenario: Republication d’une image Docker et nettoyage

- **WHEN** CAB publie une image Docker sur Forgejo, GitHub ou GitLab
- **THEN** CAB peut remplacer le contenu de la version et de `latest`
- **AND THEN** CAB confirme les tags publiés avant d’appliquer la politique de rétention à la seule image ciblée et vérifie le résultat du nettoyage

#### Scenario: Republication d’une image Docker identique

- **WHEN** CAB confirme que le tag de version et `latest` désignent déjà l’image locale
- **THEN** CAB confirme la publication sans retransmettre l’image.

#### Scenario: Vérification du registre Docker

- **WHEN** CAB vérifie les manifestes publiés sur GitLab et que le client Docker rencontre un certificat non reconnu
- **THEN** CAB applique sa politique TLS aux lectures directes du registre configuré puis vérifie l’identité de l’image et de ses deux tags.
- **AND THEN** la politique TLS du démon Docker continue de régir le transfert d’image, et un refus expose un diagnostic sans sortie brute.

#### Scenario: Premier tag Docker absent après un échec GitLab

- **WHEN** le reçu enregistre un échec du push du tag de version avant l’envoi de `latest` et que CAB confirme l’absence du tag sur le registre accessible
- **THEN** CAB conserve le reçu initial, consigne l’échec confirmé et permet une nouvelle publication demandée par l’administrateur.

#### Scenario: Deux tags Docker absents après un push GitLab terminé

- **WHEN** le reçu de CAB indique que le push a terminé, mais que la vérification a échoué
- **THEN** CAB peut constater l’absence des deux manifestes si le registre répond pour le dépôt configuré et confirme l’absence de la version et de `latest`.
- **AND THEN** CAB conserve la tentative initiale, consigne l’échec confirmé et réautorise une nouvelle demande manuelle. Une vérification partielle ou un refus d’accès conserve la protection.
- **AND THEN** CAB autorise une série bornée de nouvelles lectures sous cette règle pour les reçus historiques qui ne l’ont jamais appliquée.

#### Scenario: Publication Docker incomplète

- **WHEN** un envoi ou la confirmation d’un tag échoue
- **THEN** CAB laisse les anciennes versions en place et signale l’échec dans le reçu

#### Scenario: Suppression limitée ou incertaine

- **WHEN** la forge refuse une suppression, que son résultat reste incertain ou qu’un ancien alias GitHub partage une version conservée
- **THEN** CAB protège les tags publiés, expose la limite ou l’échec dans le reçu et conserve la protection des effets indéterminés

#### Scenario: Republication d’un paquet Debian

- **WHEN** un paquet du même nom est déjà attaché à la release du tag
- **THEN** CAB assure la disponibilité du paquet publié sous ce nom et préserve les autres pièces jointes

#### Scenario: Rétention des sept publications Debian

- **WHEN** CAB confirme une publication Debian avec `PROJECT_DEBIAN_RETENTION=7`
- **THEN** CAB garde la version publiée et les six précédentes du même paquet et de la même architecture
- **AND THEN** CAB retire les pièces jointes ou liens Debian en excédent et vérifie le résultat

#### Scenario: Politique de rétention par format

- **WHEN** CAB confirme une publication manuelle ou automatique
- **THEN** CAB applique `PROJECT_DEBIAN_RETENTION` par nom de paquet et architecture et `PROJECT_DOCKER_RETENTION` par image, sur la forge de publication
- **AND** une valeur absente, vide ou égale à `0` désactive le nettoyage
- **AND** CAB conserve les releases, tags Git et artefacts d’autres séries
- **AND** la version publiée est toujours conservée et l’alias Docker `latest` ne compte pas comme une version supplémentaire

#### Scenario: Garanties de nombre et de durée cumulées

- **WHEN** la politique vaut `N`, `JD` ou `N,JD` pour des entiers non négatifs
- **THEN** CAB conserve l’union des N versions les plus récentes, publication courante comprise, et des versions âgées d’au plus J jours selon les composantes présentes
- **AND** `0,700D` applique uniquement la garantie de 700 jours
- **AND** les artefacts à date inconnue sont conservés lorsqu’une durée est appliquée

#### Scenario: Liste OCI absente et inventaire GitLab autorisé

- **WHEN** la réconciliation GitLab du même reçu constate deux manifestes absents et reçoit HTTP 404 sur la liste OCI du dépôt ciblé
- **THEN** CAB peut confirmer l’absence si l’API GitLab authentifiée répond avec un inventaire exhaustif qui identifie le projet, le chemin du registre et l’absence des références attendues.
- **AND THEN** CAB conserve les observations dans le reçu et conserve UNKNOWN si l’API échoue ou présente un résultat incomplet ou divergent.

### Requirement: Détail de la dernière construction d’artefact

La Fabrique MUST présenter par format Debian et Docker la construction la plus récente documentée par un reçu manuel ou une étape native CICD ou CICDF. Son détail MUST indiquer son origine, son état et sa version lorsqu’ils sont connus.

#### Scenario: Construction native après un échec manuel

- **WHEN** une étape native de construction a réussi après un échec manuel du même format
- **THEN** la Fabrique affiche et permet d’ouvrir le reçu de la réussite native

#### Scenario: Échec plus récent ou demande manuelle active

- **WHEN** une tentative plus récente échoue ou qu’une demande manuelle reste active ou indéterminée
- **THEN** la Fabrique affiche cette tentative et conserve ses diagnostics disponibles

#### Scenario: Livraison sans construction commencée

- **WHEN** l’étape native reste en attente
- **THEN** cette étape ne remplace pas un résultat de construction déjà observé

### Requirement: Saisie groupée du fournisseur et de sa clé

CAB SHALL permettre à un administrateur d’ajouter une clé API facultative dans l’Overview de création ou d’édition du fournisseur. La saisie est masquée par défaut et un bouton œil permet de la contrôler. CAB SHALL associer la clé chiffrée au TPM dans la table des clés API dans la même transaction que le fournisseur.

#### Scenario: Valider une clé avec les URL

- **WHEN** un administrateur enregistre les URL et une clé
- **THEN** CAB crée ou édite le fournisseur et ajoute la clé associée
- **AND** les lectures n’exposent ni secret ni chiffré

#### Scenario: Refus de la clé

- **WHEN** CAB ne peut pas enregistrer la clé
- **THEN** la transaction laisse les données du fournisseur dans leur état initial

### Requirement: Synchronisation du catalogue OpenAI avec ses tarifs

CAB SHALL préconfigurer un fournisseur OpenAI avec les URL officielles et actualiser les modèles accessibles avec une clé API associée. Le secret SHALL être transmis uniquement aux points d’accès HTTPS officiels nécessaires au catalogue et au contrôle de la clé. L’actualisation automatique du catalogue SHALL choisir un seul créneau aléatoire par journée UTC pour chaque source de catalogue.

#### Scenario: Rafraîchir le catalogue OpenAI

- **WHEN** la clé donne accès au catalogue et que la grille tarifaire est valide
- **THEN** CAB publie les modèles et rapproche par identifiant exact les tarifs Standard par million de tokens pour l’entrée, la sortie, la lecture et chaque durée d’écriture disponible
- **AND** les prix non renseignés restent indisponibles

#### Scenario: Source indisponible

- **WHEN** la clé manque ou une récupération échoue
- **THEN** CAB conserve le dernier catalogue valide et indique le défaut sans exposer le secret

### Requirement: Dernière actualisation des catalogues fournisseurs

CAB SHALL rendre les URL HTTP et HTTPS du tableau Fournisseurs cliquables. La coche et la croix SHALL ouvrir un aperçu du dernier essai d’actualisation, de son résultat et de la dernière réussite connue.

#### Scenario: Utiliser une clé liée

- **WHEN** le catalogue a des clés associées
- **THEN** CAB utilise la seule clé valide disponible ou en sélectionne une au hasard si plusieurs sont valides
- **AND** CAB conserve le dernier catalogue valide si aucune clé valide ne permet l’actualisation ou que l’essai échoue

### Requirement: État et mesures des clés API

CAB SHALL vérifier chaque clé auprès de son fournisseur et tenter ensuite de récupérer ses quotas ou son crédit suivant l’API disponible. CAB SHALL planifier un créneau aléatoire par clé et par fenêtre UTC de quatre heures et permettre une actualisation manuelle depuis la colonne Actions. La table PostgreSQL des clés SHALL conserver le dernier résultat et la dernière actualisation réussie. Les données affichables SHALL être disponibles dans l’instantané PostgreSQL et synchronisées par Electric.

#### Scenario: Contrôle réussi avec des données partielles

- **WHEN** la clé est valide et que le fournisseur expose certaines mesures
- **THEN** CAB enregistre et présente les mesures selon leur unité et leur périmètre
- **AND** les mesures absentes restent explicitement indisponibles

#### Scenario: Afficher l’état de la clé et la dernière réussite

- **WHEN** l’administrateur sélectionne la coche verte ou la croix rouge
- **THEN** l’aperçu indique la dernière vérification et son résultat sans révéler la clé
- **AND** le tableau affiche la dernière actualisation réussie même si une tentative ultérieure échoue

#### Scenario: Limites OpenAI

- **WHEN** la clé OpenAI valide donne accès aux limites de fine-tuning ou à des en-têtes de débit documentés
- **THEN** CAB présente ces limites avec leur périmètre, dont le modèle pour le fine-tuning
- **AND** CAB indique le crédit comme indisponible lorsque la clé ne donne pas accès à cette donnée

### Requirement: Confirmation OCI et réconciliation des publications Docker

CAB MUST confirmer la version et latest avant toute suppression d'anciens tags, y compris lorsque l’identifiant Docker local représente le descripteur de l'index ou du manifeste OCI. La confirmation par descripteur exige que chaque tag pointe vers l'empreinte attendue.

#### Scenario: Image OCI avec attestations

- **WHEN** l’identifiant local est l’empreinte de l'index OCI et les deux tags distants pointent vers cet index
- **THEN** CAB confirme la publication et peut poursuivre la politique de rétention.

#### Scenario: Réconciliation administrative d'une confirmation incertaine

- **WHEN** l'administration fournit le reçu UNKNOWN précis à l'étape registry-confirmation, la version et l'empreinte attendues, et CAB vérifie la configuration, l'image locale et les tags distants
- **THEN** CAB conserve le reçu initial, enregistre la confirmation observée sur le même reçu et libère sa protection sans push ni suppression.
- **AND WHEN** une preuve manque ou diverge
- **THEN** CAB conserve le reçu UNKNOWN et sa protection.

### Requirement: Conservation des manifestes OCI dans la rétention Forgejo

CAB MUST exclure les entrées de paquet Forgejo adressées par empreinte de la rétention des tags Docker. Il MUST conserver la validation des tags, l’isolement par image et la confirmation avant suppression.

#### Scenario: Inventaire Forgejo comportant des manifestes OCI

- **WHEN** l’inventaire mélange les tags Docker et des versions nommées sha256 suivies de leur empreinte
- **THEN** CAB peut retirer les seuls anciens tags et ne supprime aucune entrée adressée par empreinte.

#### Scenario: Reçu historique rejeté par l’inventaire Forgejo

- **WHEN** une publication exclusivement Docker Forgejo a émis un effet et reste UNKNOWN pour réponse de forge invalide sans détail, et l'administration vérifie les tags et l'image attendue selon le contrat de réconciliation
- **THEN** CAB consigne la confirmation observée sur le même reçu, conserve l'état initial et libère la protection sans push ni nettoyage.

### Requirement: Suivi et notification des publications d’artefacts

CAB MUST ouvrir l’overview dès la demande manuelle et suivre le même reçu. CAB MUST afficher la progression réelle avec une coche verte par étape réussie et une croix rouge interactive par étape en échec ou indéterminée. Il MUST retirer le résultat de publication en bas du bloc de forge.

#### Scenario: Parcours adapté à l’artefact

- **WHEN** un ou deux types d’artefacts sont publiés
- **THEN** CAB affiche les préparatifs et pour Docker la connexion, l’envoi, la confirmation des tags et la rétention, et pour Debian la vérification des tags Git, la publication vérifiée et la rétention
- **AND THEN** un clic sur l’erreur révèle son diagnostic public sans exposer de secret ni de sortie brute.

#### Scenario: Notification terminale commune

- **WHEN** une publication manuelle ou une livraison automatique se termine
- **THEN** CAB publie une seule notification terminale horodatée, regroupant Docker et Debian et leurs forges le cas échéant, avec logos, états et diagnostics développables
- **AND THEN** CAB conserve la distinction entre réussite, échec, résultat indéterminé et publication non exécutée.

### Requirement: Prévol d’accès au registre Docker des forges

CAB MUST vérifier l’accès à l’inventaire des versions sur Forgejo, GitHub et GitLab avant le premier effet de publication Docker. Pour GHCR, CAB MUST refuser un jeton personnel finement configuré et présenter un diagnostic sur le jeton classique et les habilitations de lecture, d’envoi et de rétention, sans exposer le jeton.

#### Scenario: Refus de configuration ou de lecture du paquet

- **WHEN** le jeton personnel est finement configuré ou la lecture de l’inventaire du registre retourne 401 ou 403
- **THEN** CAB consigne l’échec au prévol avec les habilitations propres à la forge et ne lance aucun étiquetage Docker ni envoi.

#### Scenario: Paquet personnel détenu par le compte authentifié

- **WHEN** le compte GitHub authentifié possède le namespace personnel du dépôt
- **THEN** CAB inventorie les versions et opère la rétention par le chemin authentifié du compte, y compris pour un paquet privé.

### Requirement: Diagnostic de l’admission des artefacts

CAB MUST conserver l’exclusion des opérations d’artefact incompatibles pour un même projet. La Fabrique MUST distinguer une demande refusée d’une construction lancée et afficher le reçu, l’origine, l’état et l’horodatage de l’opération bloquante quand ces données sont connues.

#### Scenario: Une publication bloque une construction

- **WHEN** une construction est refusée par une publication active ou incertaine du projet
- **THEN** le diagnostic indique la forge, le reçu de publication et son état, distincts de la demande de construction.

#### Scenario: Refus certain de lancement du worker

- **WHEN** le système refuse le lancement du worker avant toute exécution de la construction ou de la publication
- **THEN** CAB enregistre FAILED avec la preuve du non-lancement et admet une demande ultérieure.
- **AND WHEN** le résultat d’un effet lancé est indéterminé
- **THEN** CAB conserve la protection du reçu incertain.

#### Scenario: Réconciliation visible d’une publication Docker

- **WHEN** sur Forgejo, GitHub ou GitLab un reçu UNKNOWN indique une confirmation du registre indéterminée après l’envoi
- **THEN** l’Overview de la forge permet de vérifier les tags distants du même reçu et les boutons de publication concernés mentionnent le verrou.
- **AND THEN** CAB ne libère la protection que lorsque les tags pointent vers l’image locale attendue et vers l’identité enregistrée au moment du plan lorsqu’elle existe. La vérification n’envoie ni ne supprime aucun artefact.

#### Scenario: Réconciliation autonome des reçus avec une empreinte prouvée

- **WHEN** CAB possède l’image et le tag enregistrés avant envoi et le reçu prouve que seul le résultat de la confirmation est indéterminé
- **THEN** CAB vérifie de lui-même les tags distants sur Forgejo, GitHub ou GitLab, avec une reprise bornée sur le même reçu en cas de refus temporaire.
- **AND THEN** un résultat divergent ou une preuve insuffisante conserve la protection. Les reçus historiques sans empreinte enregistrée restent accessibles à la vérification explicite de l’Overview.

### Requirement: Prévol des branches protégées pour la synchronisation GitLab

CAB MUST distinguer un envoi interdit sur GitLab d’un remplacement non fast-forward interdit par les règles applicables lorsque les observations sont suffisantes. Le prévol MUST être revérifié à la confirmation. Tout envoi admissible MUST conserver la transaction atomique et les leases explicites.

#### Scenario: Historique local divergent et remplacement interdit

- **WHEN** la branche GitLab observée correspond à celle de l’aperçu, Git local ne prolonge pas sa tête et aucune règle de protection applicable n’autorise le force push
- **THEN** CAB indique le refus avant tout envoi et conserve la règle de protection.

#### Scenario: Envoi admissible

- **WHEN** GitLab autorise le mouvement proposé, notamment un fast-forward avec droit d’envoi
- **THEN** CAB conserve la synchronisation confirmée de la branche et des tags.

#### Scenario: Règle non attestable

- **WHEN** CAB ne peut pas attester la règle ou l’ascendance
- **THEN** GitLab reste l’autorité au moment de l’envoi et CAB conserve le diagnostic de retour existant.

### Requirement: Présentation des réglages dans l’éditeur de projet

L’éditeur de projet MUST afficher les réglages dans une grille compacte à deux
colonnes de même largeur sur écran large, et une seule colonne sur écran étroit.
Chaque champ MUST être placé sous son nom cliquable. L’aide MUST s’ouvrir dans un dialogue dédié à la variable.

#### Scenario: Édition des politiques de rétention

- **WHEN** un administrateur ouvre l’éditeur d’un projet
- **THEN** les deux champs de rétention sont disponibles avec un défaut de `0`
- **AND** une politique invalide est refusée à l’enregistrement

#### Scenario: Ordre des variables

- **WHEN** un administrateur ouvre l’éditeur
- **THEN** CAB présente successivement PROJECT_ID et PROJECT_NAME, PROJECT_LANGUAGES et PROJECT_FRAMEWORKS, PROJECT_DB et PROJECT_SPECIFICATIONS, PROJECT_DOCKERED et PROJECT_DOCKER_RETENTION, PROJECT_DEBIAN_PACKAGE et PROJECT_DEBIAN_RETENTION, PROJECT_VERSION et PROJECT_VERSION_POLICY, puis PROJECT_PATH en pleine largeur

#### Scenario: Projection et validation avant écriture

- **WHEN** l’éditeur est ouvert ou reçoit une mise à jour Electric
- **THEN** CAB affiche les dernières valeurs éditables de PostgreSQL sans attendre le fichier et vérifie en arrière-plan leur état par rapport à project.env
- **AND** CAB n’autorise l’enregistrement qu’après vérification de cette source et protège la saisie si une mise à jour concurrente touche un champ modifié

### Requirement: Renommage automatique de PROJECT_TYPE

CAB MUST remplacer la clé littérale PROJECT_TYPE par PROJECT_LANGUAGES lors de
la consultation des métadonnées d’un fichier project.env. Il MUST protéger
les fichiers ambigus et les modifications concurrentes.

#### Scenario: Ancienne clé valide

- **WHEN** CAB consulte un project.env contenant seulement PROJECT_TYPE
- **THEN** CAB renomme la clé par une écriture atomique vérifiée, conserve sa valeur et projette PROJECT_LANGUAGES
- **AND** CAB conserve le reste du fichier

#### Scenario: Les deux clés existent

- **WHEN** une valeur valide identique est déclarée sous les deux noms
- **THEN** CAB conserve le nom canonique et retire la déclaration redondante
- **WHEN** leurs valeurs diffèrent ou que les déclarations sont ambiguës
- **THEN** CAB conserve le fichier et refuse la validation de son état pour l’édition

### Requirement: Affichage du dernier artefact publié dans une carte de forge

Pour chaque format activé, CAB MUST afficher une seule ligne avec les tags de la publication dont la date attestée est la plus récente sur Forgejo, GitHub et GitLab. CAB MUST conserver l’indication de dernière observation en cas d’indisponibilité.

#### Scenario: Plusieurs versions ou paquets observés

- **WHEN** la date de publication d’une image Docker ou d’un paquet Debian est postérieure à celle d’une version numériquement supérieure
- **THEN** la carte présente uniquement les tags de cette publication plus récente, dont les alias Docker observés sur la même image.

#### Scenario: Construction disponible

- **WHEN** une construction réussie du même format et de la version publiée est disponible
- **THEN** les tags affichés ouvrent son détail de construction de la Fabrique, y compris pour l’alias Docker `latest` de la même image. Le lien reprend la présentation des liens de la colonne des valeurs.

#### Scenario: Alias Docker observé sans chronologie attestée

- **WHEN** le registre indique le tag Docker `latest` sans permettre d’ordonner les publications
- **THEN** la carte affiche cet alias et les tags dont l’identité d’image commune est confirmée, sans déduire de numéro de version.

#### Scenario: Horodatage indisponible

- **WHEN** la forge ou une confirmation CAB liée au même artefact ne permet pas d’attester l’ordre de publication
- **THEN** CAB indique que la date n’est pas vérifiée et ne choisit pas selon le numéro de version ou l’ordre des noms.

#### Scenario: Lien Debian GitLab confirmé

- **WHEN** CAB confirme le lien d’un paquet Debian publié sur GitLab
- **THEN** CAB mémorise la date de confirmation, liée à l’identité et à la destination du lien confirmé. Une modification du lien invalide cette preuve pour le nouvel artefact.

### Requirement: Métadonnées de base de données et de spécification

CAB MUST écouter, valider et projeter PROJECT_DB et PROJECT_SPECIFICATIONS
via les métadonnées du projet existantes. Les révisions et la validation de
la source avant enregistrement MUST s’appliquer aux deux variables.

#### Scenario: Valeurs par défaut

- **WHEN** les clés sont absentes ou vides
- **THEN** PROJECT_DB est vide et PROJECT_SPECIFICATIONS vaut OpenSpec
- **AND** CAB affiche OpenSpec et projette la valeur sans écrire la clé à la lecture

#### Scenario: Déclaration d’une base et de ses composants

- **WHEN** PROJECT_DB contient une liste séparée par virgules et PROJECT_SPECIFICATIONS désigne un outil
- **THEN** CAB affiche les icônes pour les technologies reconnues, dans l’ordre de déclaration pour la base
- **AND** les noms des technologies inconnues restent lisibles en texte

### Requirement: Lecture compacte et détail du modèle fournisseur

Le catalogue des modèles MUST afficher au plus deux lignes de texte par cellule,
avec une ellipse en cas de dépassement. Chaque cellule de données MUST réserver au moins deux hauteurs de ligne. Les montants restent sur une ligne. Les colonnes tarifaires MUST s’intituler
T in/M, T out/M, Re/M et Wr/M, avec des largeurs adaptées à l’écran qui
gardent 999 $ visible. Dans le tableau en colonnes, Sorties MUST disposer
de plus de largeur qu’Entrées.

#### Scenario: Nom visible du modèle

- **WHEN** un nom lisible est enregistré
- **THEN** seule cette valeur est visible dans la colonne Modèles
- **AND** l’identifiant technique reste utilisable pour la recherche et remplace le nom si celui-ci manque

#### Scenario: Ouvrir les données d’un modèle

- **WHEN** un administrateur sélectionne le nom d’un modèle
- **THEN** CAB présente dans un overview de lecture l’identifiant, le fournisseur, les données normalisées et les métadonnées enregistrées pour ce modèle
- **AND** les différents tarifs d’écriture cache disponibles restent consultables dans le détail

### Requirement: Terminal isolé dans le détail d’une session CAB

Le détail d’un RUN MUST afficher le bloc de session sur toute la largeur disponible, sans panneau Terminal sur ordinateur et mobile. L’API du terminal MUST conserver ses contrôles d’accès et son isolation.

#### Scenario: Ouverture explicite

- **WHEN** un utilisateur autorisé ouvre le détail d’un RUN sur ordinateur ou mobile
- **THEN** le bloc de session occupe toute la largeur disponible
- **AND** la page ne présente aucun panneau Terminal et ne demande pas l’ouverture d’un shell

#### Scenario: Shell dans l’atelier

- **WHEN** un administrateur demande explicitement l’ouverture d’un terminal via l’API Web pour un RUN actif
- **THEN** CAB lie le terminal au RUN et à la session Web
- **AND** le shell interactif est root dans son espace de noms à partir d’un utilisateur hôte non privilégié
- **AND** le projet est consultable en lecture seule selon les protections de l’atelier, le réseau est isolé et la console possède un répertoire d’écriture dédié

#### Scenario: Fin et reprise

- **WHEN** le client ferme le terminal ou que le RUN se termine
- **THEN** CAB arrête le shell et libère le pseudo-terminal
- **AND** une perte de connexion ferme le terminal après une attente bornée et aucune console ne reprend automatiquement

### Requirement: Admission durable avant modification de la version
CAB MUST enregistrer la livraison et ses étapes avant de modifier la version
du projet. Une livraison déjà enregistrée MUST conserver ses étapes et reçus.

#### Scenario: Connecteur perdu avant admission
- **WHEN** le contrôle final de liaison refuse le connecteur avant la création de la livraison
- **THEN** CAB conserve la version du projet et la proposition encore applicable
- **AND** après rétablissement du connecteur et vérification des prérequis, le même RUN peut reprendre la publication avec la même version

### Requirement: Fermeture après rendu local pour le nouveau profil
CAB MUST attendre la génération et la vérification des rapports du change et du projet après la fin observée du travail de la session de codage. Pour le profil qui reporte les statistiques en Clôture, CAB MUST établir le reçu final sur les fichiers locaux, sans commit ni envoi distant de clôture.

#### Scenario: Rendu terminé après livraison Git
- **WHEN** les effets requis de publication sont confirmés et les rapports générés à la fin de Clôture sont vérifiés
- **THEN** CAB rend le RUN CLOSED et conserve les rapports locaux pour la prochaine publication.

### Requirement: Travail de fond CAB borné
CAB MUST éviter de relire les métadonnées locales stables au rattrapage ordinaire, traiter régulièrement les RUN actifs et examiner les clôtures historiques par lots. La supervision MCP MUST rester permanente et conserver les échéances des opérations en cours ainsi que les protections des effets inconnus.

#### Scenario: Sources de métadonnées stables
- **WHEN** un contrôle de secours confirme que les sources de métadonnées ont conservé leurs signatures après une synchronisation réussie
- **THEN** CAB ne relance pas la synchronisation de ces sources

#### Scenario: Réconciliation concurrente
- **WHEN** un RUN actif ou une reprise MCP requiert un traitement pendant un balayage historique
- **THEN** CAB conserve une cadence propre aux files actives et applique les gardes existantes avant chaque effet

### Requirement: Restitution des ressources propres au RUN

CAB MUST nettoyer uniquement les répertoires temporaires dont l’identité et l’attribution au RUN sont établies. CAB MUST préserver les preuves durables, les autres RUN et une ressource dont une opération reste active ou indéterminée.

#### Scenario: Banc réservé et inutilisé
- **WHEN** le RUN détient un banc sans activité
- **THEN** CAB le restitue automatiquement.

#### Scenario: Banc utilisé sans vérification du nettoyage
- **WHEN** les reçus distincts de nettoyage et de vérification corrélés au banc et postérieurs à sa dernière utilisation manquent
- **THEN** CAB le garde protégé et la validation du Nettoyage attend la preuve ou la réconciliation de l’effet. Le codeur fournit et fait exécuter par CAB les opérations dépendantes du contenu du test.

#### Scenario: Atelier identifié et verrous de la session
- **WHEN** les opérations sont terminées et l’atelier appartient au RUN
- **THEN** CAB nettoie l’atelier et libère les verrous de fichiers vérifiés dont le RUN est titulaire.
- **AND** la restitution conserve le contenu préparé dans l’index Git de session et ne rend aucune réservation d’un pair.

### Requirement: Typographie adaptative du Résumé des étapes du cycle

Le détail de session MUST appliquer les tailles de police de référence suivantes dans « Étapes du cycle → Résumé » et ses commandes de navigation. Les tailles sont exprimées en pixels CSS pour une échelle générale de 100 %.

L’échelle générale de police MUST rester applicable. Au-delà du Full HD, la présentation existante MUST rester applicable.

#### Scenario: Consulter le Résumé aux quatre largeurs de référence

- **WHEN** le sous-onglet Résumé est affiché à l’une des quatre largeurs de référence
- **THEN** les polices calculées correspondent à la grille et à l’échelle générale de police
- **AND** les deux tableaux conservent toutes leurs lignes et leur défilement horizontal lorsqu’il est nécessaire

| Élément | Full HD 1 920 | HD 1 366 | Tablette 768 | Mobile 390 |
| --- | ---: | ---: | ---: | ---: |
| Onglet parent Étapes du cycle | 17 | 16 | 16 | 15 |
| Sous-onglets Résumé et étapes numérotées | 15 | 14 | 14 | 13 |
| Titres des trois sections | 19 | 18 | 18 | 17 |
| Total des cycles, durée, rôles, tokens et coûts | 16 | 15 | 14 | 14 |
| Numéro et intitulé de chaque étape | 16 | 15 | 15 | 14 |
| Métriques de chaque étape | 14 | 13 | 13 | 12 |
| Texte d’aide | 15 | 14 | 14 | 13 |
| En-têtes et cellules des deux tableaux | 12 | 12 | 12 | 12 |

#### Scenario: Consulter une étape ou utiliser une largeur supérieure au Full HD

- **WHEN** le développeur consulte un panneau d’étape numéroté ou ouvre le Résumé au-delà de 1 920 pixels CSS
- **THEN** les contenus de ces panneaux conservent leur typographie habituelle

### Requirement: Écoute TCP paramétrable de CAB

Le service système CAB MUST écouter par défaut sur toutes les interfaces IPv4
et IPv6 disponibles au port TCP 8790, y compris si aucun réglage réseau n’est
présent. Le socket Unix MUST rester utilisable indépendamment de
l’adresse et du port TCP.

#### Scenario: Installation neuve sans réglage réseau
- **WHEN** CAB démarre sans champs d’écoute dans sa configuration
- **THEN** les interfaces réseau disponibles servent CAB sur le port TCP 8790

#### Scenario: Écoute restreinte et port personnalisé
- **WHEN** l’administrateur enregistre une adresse IP et un port valides puis redémarre le service
- **THEN** le serveur écoute sur l’adresse et le port choisis et le socket Unix reste utilisable

### Requirement: Administration de l’écoute TCP de CAB

Dans Serveur Web, un administrateur MUST pouvoir sélectionner toutes les
interfaces ou une adresse IP locale, et un port TCP de 1 à 65535. Les champs
`web_listen_host` et `web_listen_port` MUST être validés et conservés dans
`/etc/cab/cab.json`. Le service MUST indiquer les réglages en attente et les
appliquer à son redémarrage.

#### Scenario: Paramètres modifiés
- **WHEN** l’administrateur enregistre de nouveaux réglages d’écoute
- **THEN** l’administration indique qu’un redémarrage est nécessaire

#### Scenario: Valeur de configuration invalide
- **WHEN** l’administrateur soumet une adresse mal formée ou un port hors limites
- **THEN** la configuration est refusée et la valeur enregistrée est conservée

### Requirement: Accès direct par une adresse IP locale

CAB MUST reconnaître comme hôte HTTP l’adresse IP locale réellement jointe.
L’authentification, les contrôles CSRF et la liste des noms d’hôtes autorisés
MUST rester applicables.

#### Scenario: Accès Web direct par adresse IP
- **WHEN** le navigateur joint CAB sur une adresse IP locale appartenant à l’écoute active
- **THEN** CAB accepte cette adresse comme hôte direct et applique l’authentification et la protection CSRF habituelles
- **AND** les noms DNS continuent de suivre la liste des hôtes autorisés

### Requirement: Suppression d’un projet depuis sa configuration

La carte Configuration MUST proposer aux administrateurs une corbeille à gauche du bouton de modification. La purge CAB MUST être sélectionnée pour accéder à la confirmation. La suppression du dossier MUST être facultative. Le serveur MUST exiger une confirmation définitive liée à la sélection et à l’état courant du projet.

#### Scenario: Présentation cohérente des actions de configuration

- **WHEN** la carte Configuration présente les actions Modifier et Supprimer
- **THEN** la corbeille MUST être placée à gauche du stylo. Les deux pictogrammes MUST avoir les mêmes dimensions et utiliser une présentation sans cadre apparent.

#### Scenario: Sélection et récapitulatif

- **WHEN** l’administrateur active la corbeille
- **THEN** CAB MUST présenter les deux cases décochées et les boutons Valider et Annuler. Valider MUST rester désactivé tant que la purge CAB est décochée, puis ouvrir une seconde fenêtre qui récapitule le projet, les effets sélectionnés et le chemin absolu du dossier si celui-ci est concerné.

#### Scenario: Annulation ou confirmation manquante

- **WHEN** l’administrateur annule à l’une des deux étapes ou la confirmation définitive est absente
- **THEN** CAB MUST conserver toutes les données du projet et son dossier

#### Scenario: Purge des données CAB

- **WHEN** l’administrateur confirme la purge CAB seule
- **THEN** CAB MUST retirer le projet du catalogue et effacer ses données et relations, notamment ses changes, ses sessions et ses RUN, tout en préservant son dossier et les données des autres projets

#### Scenario: Purge des données CAB et suppression du dossier

- **WHEN** l’administrateur confirme les deux choix et les vérifications sont satisfaites
- **THEN** CAB MUST aussi effacer récursivement la racine enregistrée, sans suivre les liens symboliques ni supprimer le contenu d’un montage ou d’un autre projet

#### Scenario: Projet ou racine protégés

- **WHEN** une activité CAB reste en cours, un effet est indéterminé, des relations étrangères sont menacées, l’état confirmé a changé ou la racine demandée est dangereuse ou hors du dossier de projets configuré
- **THEN** CAB MUST refuser l’effet concerné et indiquer son motif

### Requirement: Purge des RUN importés lors d’une suppression complète

CAB MUST distinguer la protection d’import d’un RUN dont la clôture est
vérifiable d’un RUN dont l’état terminal reste à établir.

#### Scenario: Suppression complète après la clôture prouvée d’un RUN importé

- **WHEN** l’administrateur choisit la purge CAB et la suppression du dossier et que CAB vérifie la clôture d’un RUN protégé par l’import historique
- **THEN** CAB MUST poursuivre la suppression si les autres vérifications réussissent. CAB MUST purger les enregistrements du RUN avec ceux du projet et préserver les instantanés SQLite hérités qui peuvent contenir plusieurs projets.

### Requirement: Distribution Debian des modèles de projet

Le paquet Debian CAB MUST fournir les modèles statiques du projet `template` à partir de leurs copies versionnées dans `integrations/templates/`. Il MUST les installer dans `/usr/share/cab/templates/` sous leurs noms d'origine et avec leur contenu intact.

#### Scenario: Installation du paquet CAB

- **WHEN** le paquet Debian CAB est installé ou mis à jour
- **THEN** `AGENTS.md`, `CODING_RULES.md`, `.gitignore` et les cinq squelettes de documentation sont lisibles dans `/usr/share/cab/templates/`
- **AND** les répertoires `/usr/share/cab/prompts/` et `/usr/share/cab/mandats/` conservent leurs emplacements.

### Requirement: Versionnage du RUN selon les mandats

Sans publication ni livraison autorisée, CAB MUST consigner la conservation
de la version ou de son absence à l’étape Versionning des nouveaux RUN.
Une autorisation tardive MUST entraîner la réévaluation avant effet. NV MUST
conserver la version et les tags, et MAY accompagner un commit local explicitement
autorisé. CICD et CICDF MUST neutraliser NV. Le choix valide du développeur MUST
primer. GIT et GITF MUST respecter NV.

#### Scenario: RUN NV avec commit autorisé
- **WHEN** la version courante est 2.9.4.7 et que NV est le seul mandat qui traite du versionnage
- **THEN** l’étape Versionning consigne la conservation de 2.9.4.7 et le commit autorisé laisse le numéro et les tags intacts.

#### Scenario: Mandat de livraison et NV
- **WHEN** NV est associé à CICD ou CICDF
- **THEN** CAB applique le parcours de versionnage du mandat de livraison et les contrôles de sélection usuels.

#### Scenario: Projet sans version initiale
- **WHEN** la session porte NV et que le projet ne possède aucun numéro
- **THEN** CAB conserve cet état et permet un commit local explicitement autorisé sans tag.

#### Scenario: GIT avec NV
- **WHEN** un change porte GIT et NV et possède un numéro courant
- **THEN** CAB publie le commit du change et conserve le numéro et les tags locaux et distants.

#### Scenario: GITF avec NV sans premier numéro
- **WHEN** un projet configuré sans version porte GITF et NV
- **THEN** CAB publie la branche sans initialiser de numéro et conserve le reçu de livraison.

#### Scenario: Nouveau RUN avec travail local seulement

- **WHEN** aucun mandat ni aucune demande explicite ne prévoit une publication ou livraison
- **THEN** CAB consigne la version actuelle ou son absence à l’étape 5 sans calculer d’incrément

#### Scenario: Publication autorisée après le versionnage local

- **WHEN** une publication versionnée est autorisée après la conservation à l’étape 5
- **THEN** CAB requalifie le versionnage sur la version courante avant l’effet autorisé

#### Scenario: Reprendre un RUN existant

- **WHEN** un RUN antérieur reprend après la mise à jour
- **THEN** il conserve la politique appliquée à son cadrage et les reçus de la version déjà choisie

#### Scenario: Cible identique à la version conservée
- **WHEN** GIT ou GITF porte NV et la cible du contrat correspond à la version courante
- **THEN** CAB MUST traiter la cible comme une conservation sans sélectionner une nouvelle version ni créer de tag

#### Scenario: RUN Git NV qualifié avant la mise à jour de CAB
- **WHEN** un RUN de portée change sous GIT et NV conserve une cible antérieure attestée et que sa branche et la version publique avancent
- **THEN** CAB MUST reconnaître une conservation existante ou un reçu corrélé d’alignement sans écriture
- **AND** CAB MUST reprendre le même RUN sur la version courante et conserver le contrat, les reçus et les protections du worktree

#### Scenario: Préparation de version incertaine
- **WHEN** une tentative de préparation ultérieure est indécise ou que l’alignement historique a modifié des fichiers
- **THEN** CAB MUST refuser l’utilisation de cet alignement comme preuve de conservation

### Requirement: Publication Git du change ou du projet

Les mandats GIT et GITF MUST utiliser les contrôles, reçus et étapes Git de
CICD et CICDF, respectivement. Ils MUST exclure tout build, publication ou
vérification d'artefact. CAB MUST refuser un contrat de publication
incompatible avant effet Git.

#### Scenario: GITF sur un projet avec construction activée
- **WHEN** GITF est invoqué sur un projet configuré pour Debian ou Docker
- **THEN** CAB publie les fichiers admissibles du projet avec les contrôles Git et ne lance aucun effet d'artefact.

### Requirement: Suppression complète après indexation SGS interrompue

CAB MUST permettre la suppression complète si le seul blocage est un reçu
SGS incertain d’un job arrêté qui concerne exclusivement l’indexation de
`STATISTICS.md` dans le projet à effacer. CAB MUST réévaluer ces conditions
avant l’effet et empêcher l’admission d’un nouveau job SGS pendant la
suppression. Les autres protections de la suppression restent applicables.

#### Scenario: Suppression de CAB et du dossier

- **WHEN** l’administrateur confirme les deux choix et que le seul blocage est le reçu d’un job SGS arrêté limité à l’indexation de `STATISTICS.md`
- **THEN** CAB MUST supprimer le projet et son dossier sans lire, réconcilier ni réindexer le rapport, quel que soit son contenu

#### Scenario: Effet SGS toujours protégé

- **WHEN** le dossier doit être conservé, un job SGS est actif ou son effet ne se limite pas à l’indexation du rapport global du projet
- **THEN** CAB MUST conserver la protection applicable et refuser la suppression tant que le blocage persiste

### Requirement: Remise à zéro d’un change pour reprise complète
CAB MUST vérifier un change archivé ou ouvert et partiellement réalisé, et faire approuver l’empreinte des effets pour le parcours historique de remise à zéro. CAB MUST refuser les accès concurrents et protéger les contributions d’autres archives hébergées par le change. Les nouvelles révisions de RCF et RCFP MUST suivre le parcours de conservation d’historique défini par le catalogue Actions.

#### Scenario: Exécution sur un change autorisé
- **WHEN** la confirmation correspond au prévol du RUN historique sous NV et que les chemins sont inchangés
- **THEN** CAB réouvre l’archive si nécessaire, décoche les tâches, retire les preuves approuvées et le rapport SGS
- **AND** le RUN peut poursuivre les douze étapes jusqu’au nouvel archivage

#### Scenario: Effet incertain ou autre activité
- **WHEN** une autre session détient le change, qu’un chemin diverge ou que l’effet est incertain
- **THEN** CAB refuse toute nouvelle remise à zéro et conserve le reçu disponible

#### Scenario: Nouveau RUN RCF ou RCFP conforme à ACL
- **WHEN** le développeur valide une reprise fondée sur une révision du prompt qui conserve l’historique
- **THEN** le parcours CAB qualifie la cible ouverte ou le successeur dans son RUN sous NV avec ses propres preuves
- **AND** la procédure ne demande aucune remise à zéro et préserve les rapports et preuves antérieurs

### Requirement: Actualisation de l’état des incidents par Electric

CAB MUST actualiser la page courante du tableau des incidents lorsqu’Electric signale un changement de la liste des états. Le flux MUST limiter les données à l’identifiant de l’incident, à son projet et à son état. Le serveur MUST filtrer sur le projet autorisé avant de transmettre la requête.

#### Scenario: Résolution dans une autre session

- **WHEN** un incident du projet affiché passe à l’état résolu
- **THEN** le tableau relit sa page sans attendre l’intervalle de rafraîchissement périodique et conserve ses filtres.

#### Scenario: Transport indisponible ou projet non autorisé

- **WHEN** le transport Electric est indisponible
- **THEN** le tableau conserve son rafraîchissement HTTP périodique
- **AND** un demandeur sans accès au projet ne reçoit aucune donnée pour ce projet.

### Requirement: Registre global des incidents des projets
Le menu Projets MUST proposer la page globale Incidents. Le registre MUST limiter la recherche, la pagination et le flux d’actualisation aux incidents rattachés aux projets autorisés. La première colonne « Projets » MUST ouvrir le registre du projet de la ligne.

#### Scenario: Suivi de plusieurs projets
- **WHEN** la page globale est ouverte
- **THEN** les incidents sont répartis entre « En cours », sélectionné par défaut, et « Résolus » selon leur état
- **AND** la recherche peut porter sur le nom ou l’identifiant du projet

#### Scenario: Portée du registre et de son flux
- **WHEN** un acteur autorisé à consulter une partie des projets utilise le registre ou le flux global
- **THEN** il reçoit uniquement les incidents de ces projets, même s’il fournit ses propres paramètres de portée

#### Scenario: Résolution dans une autre session
- **WHEN** un incident visible change d’état
- **THEN** le registre relit l’onglet sélectionné et l’incident devient consultable dans le groupe correspondant

#### Scenario: Présentation commune des registres
- **WHEN** l’utilisateur consulte une page Incidents globale ou par projet
- **THEN** les onglets utilisent la typographie des onglets des Sessions et le libellé « Registre des Incidents » se trouve sous les onglets

### Requirement: Affichage de l’échéance des baux d’incident

Le registre global et le registre par projet MUST mettre à jour le tableau et
la fiche ouverte à l’échéance d’un bail. Ils MUST recalculer cette échéance
lorsque le registre reçoit un renouvellement. La disponibilité du flux Electric
MUST être propre à l’abonnement courant. Le repli HTTP périodique MUST
s’arrêter lorsque cet abonnement est opérationnel.

#### Scenario: Échéance sans événement Electric

- **WHEN** la date d’échéance d’un bail visible est atteinte sans événement Electric
- **THEN** le tableau et la fiche ouverte indiquent l’expiration.

#### Scenario: Renouvellement d’un bail

- **WHEN** le registre relit une échéance prolongée à la suite d’un signal Electric
- **THEN** la nouvelle échéance est affichée et l’ancienne échéance est annulée.

#### Scenario: Retour rapide au projet précédent

- **WHEN** l’utilisateur change de projet puis revient avant que le nouveau flux soit prêt
- **THEN** la disponibilité et les échéances du premier abonnement ne sont plus utilisées
- **AND** le repli HTTP s’arrête dès que l’abonnement courant devient opérationnel.

### Requirement: Lisibilité des registres d’incidents

Les registres global et par projet MUST afficher une coche verte accessible comme « Résolu » pour `RESOLVED` et les autres états en texte. Les colonnes hors Résumé MUST se limiter à la largeur nécessaire pour afficher chaque champ entier sur une ligne. Le Résumé MUST occuper l’espace restant, sur trois lignes au maximum avec une ellipse en cas de débordement. Si les colonnes ne tiennent plus, CAB MUST afficher une présentation compacte sans défilement horizontal.

#### Scenario: Lecture des états et du résumé dans les deux registres

- **WHEN** le registre global ou celui d’un projet affiche un incident résolu avec un long résumé
- **THEN** la colonne État montre une coche verte accessible comme « Résolu »
- **AND** en présentation tabulaire le résumé s’ajuste à l’espace laissé par les autres colonnes, avec une ellipse après trois lignes au maximum
- **AND** le résumé complet reste consultable dans l’overview

#### Scenario: Lecture lorsque les colonnes ordinaires dépassent la largeur disponible

- **WHEN** les colonnes ordinaires du registre dépassent la largeur disponible
- **THEN** l’interface utilise la présentation compacte et les champs restent consultables sans défilement horizontal

### Requirement: Liens de l’overview d’un incident

L’overview MUST conserver le résumé complet et afficher le nom du projet comme lien vers sa fiche. Si une session de codage est associée au RUN de l’incident, l’overview MUST fournir un lien vers sa vue.

#### Scenario: Navigation depuis une déclaration

- **WHEN** l’utilisateur ouvre l’overview de l’incident
- **THEN** le nom du projet ouvre sa fiche
- **AND** si le RUN est associé à une session de codage, le lien de session ouvre sa vue
- **AND** en l’absence de session associée, seul le lien vers le projet est proposé

### Requirement: Attribution des écritures au mandat GIT

GIT MUST autoriser la prise en charge d’un chemin admissible du mandat que le RUN modifie effectivement, y compris si son contenu était déjà modifié ou indexé. CAB MUST publier le contenu final complet de ce chemin. CAB MUST comparer les contenus à l’entrée et à la fin de l’écriture, exclure les chemins restés intacts et vérifier que les écritures du RUN figurent dans son index avant le commit.

#### Scenario: Fichier du RUN avec des modifications préexistantes

- **WHEN** la session modifie un fichier cadré déjà modifié localement
- **THEN** CAB indexe le contenu complet validé et le publie sur les forges sous le mandat GIT
- **AND** un autre fichier préexistant laissé intact conserve son état

#### Scenario: Fichier retouché déjà indexé en commun

- **WHEN** le RUN GIT retouche un fichier inscrit à l’index commun avant sa réservation
- **THEN** CAB publie le contenu validé si l’entrée commune est restée identique à sa capture
- **AND** CAB préserve les entrées de l’index commun hors publication

#### Scenario: Protection d’un chemin ou de sa preuve

- **WHEN** la réservation appartient à une autre session, une écriture reste à indexer ou l’index commun a changé depuis sa capture
- **THEN** CAB refuse l’opération concernée avec un diagnostic avant modification des références Git

### Requirement: Réouverture administrative d’un blocage dû à une expiration

CAB MUST permettre à l’administrateur de reprendre un RUN dont le seul blocage prouvé résulte de l’expiration d’une réservation d’écriture. L’admission MUST vérifier le reçu, le change actif, l’identité du RUN, ses chemins et son index. CAB MUST conserver le reçu de blocage. Une publication, une reprise concurrente ou un effet incertain MUST interdire cette réouverture.

#### Scenario: Ancien blocage sans livraison

- **WHEN** l’administration confirme l’inspection exacte d’un blocage dû à l’expiration et les preuves concordent
- **THEN** CAB réouvre l’étape interrompue sur le même RUN et conserve le reçu initial dans l’audit

#### Scenario: Clôture pendant une expiration récupérable

- **WHEN** la seule raison de la clôture BLOQUÉ serait une réservation expirée de la tentative active
- **THEN** CAB demande d’abord la réconciliation du passage

### Requirement: Reprise du RUN d’origine après livraison par sa reprise

CAB MUST permettre de rouvrir le RUN d’origine à son étape d’arrêt lorsqu’une livraison liée couvre le change ou une révision qualifiée à l’identique. CAB MUST préserver le reçu du blocage et contrôler le projet, le SID, le change, les sources et les effets inachevés. Le RUN d’origine MUST accomplir et valider successivement les passages restants.

#### Scenario: Reprise à l’implémentation

- **WHEN** la reprise liée a valablement livré un change dont le RUN d’origine s’est arrêté à l’étape 6
- **THEN** CAB réouvre l’étape 6 du RUN d’origine et vérifie les sources récupérées
- **AND** le RUN d’origine produit ses contrôles, sa revue et ses validations avant sa clôture

#### Scenario: Preuves divergentes

- **WHEN** la livraison, le reçu lié, le périmètre ou les sources ne correspondent pas
- **THEN** CAB refuse la reprise et indique la preuve à réconcilier

#### Scenario: Réouverture après expiration documentée
- **WHEN** la vérification couvre tous les chemins des anciennes réservations expirées et qu’aucun effet ne les protège
- **THEN** CAB MUST rouvrir le passage sans nouvelle écriture et conserver les constats d’expiration.

#### Scenario: Révision qualifiée couverte par une livraison du projet
- **WHEN** le RUN d’origine est arrêté à Publication et qu’une livraison liée atteste la même révision qualifiée et les artefacts attendus
- **THEN** CAB MUST lui permettre de contrôler cette livraison et de valider ses étapes restantes sur ses propres preuves.

#### Scenario: Installation existante attestée

- **WHEN** la livraison liée est scellée et le reçu CABU existant atteste le même propriétaire, la version et l’empreinte du paquet vérifié
- **THEN** CAB MUST pouvoir reconnaître cette installation en conservant le reçu d’origine
- **AND** un reçu incompatible, antérieur à la vérification ou dont le rapprochement est ambigu MUST empêcher la reprise

#### Scenario: Atelier refusé avant dispatch et worktree transféré

- **WHEN** l'atelier n'a émis aucun effet et les écritures concordent avec la livraison
- **THEN** CAB MUST pouvoir canoniser les alias dans le même RUN et conserver les reçus refusés
- **AND** un transfert de worktree prouvé MUST rester rattaché à son bénéficiaire et être cité par la reprise

### Requirement: Publication déjà effectuée dans un cycle repris

À l’étape Publication d’un RUN repris, CAB MUST vérifier et rattacher le reçu de la livraison liée. CAB MUST tracer le RUN qui a produit le reçu et conserver la révision de cette livraison séparément de la révision requalifiée. Le RUN d’origine MUST obtenir son propre reçu de clôture. La reprise MUST préserver les références publiées et le reçu d’installation existant.

#### Scenario: Livraison existante réutilisée

- **WHEN** le RUN d’origine atteint Publication après ses nouvelles validations
- **THEN** CAB atteste la provenance de la livraison liée sans produire de nouveau commit, tag, paquet ou reçu d’installation
- **AND** CAB clôture le RUN d’origine après la validation de son étape 12

### Requirement: État public du projet

CAB MUST lire `PROJECT_STATE` dans le fichier `project.env` du projet avec
le parseur littéral et la liste fermée de codes du parcours. PostgreSQL MUST
conserver le code anglais dans `projects.project_state`. La projection
Electric du projet MUST refléter la même valeur et rester limitée aux projets
autorisés.

#### Scenario: Déclaration valide

- **GIVEN** un projet dont le fichier déclare `PROJECT_STATE=changes_declared`
- **WHEN** CAB synchronise les métadonnées du projet
- **THEN** la colonne PostgreSQL et la projection Electric portent `changes_declared`.

#### Scenario: Valeur absente ou invalide

- **WHEN** la déclaration est absente, invalide ou ambiguë
- **THEN** la projection MUST signaler l’absence d’état déterminé et MUST NOT exposer une valeur non admise.

### Requirement: Affichage de l’état du projet

Le bloc Projet MUST afficher la ligne « État » juste après « Version » avec
le libellé français court de l’état ou « À déterminer ». La valeur MUST
ouvrir un Overview en lecture seule avec les codes anglais à gauche, leur
description française alignée à droite et la ligne courante en gras et
surlignée. Les mises à jour Electric MUST actualiser la valeur et la ligne
courante même lorsque l’Overview est ouvert.

#### Scenario: Affichage et actualisation

- **GIVEN** un projet à l’état `specification_complete`
- **WHEN** l’utilisateur ouvre l’Overview et que la projection passe à `changes_declared`
- **THEN** le bloc affiche « Changes déclarés » et la ligne `changes_declared` porte la mise en évidence.

#### Scenario: Compteurs visibles et actualisés
- **GIVEN** un projet dont CAB a observé les publications et les changes
- **WHEN** l’utilisateur ouvre l’Overview de l’état du projet
- **THEN** CAB MUST afficher les quatre compteurs de publications Docker et de paquets, puis des changes ouverts et archivés.
- **AND** Electric MUST actualiser les valeurs même lorsque l’Overview est ouvert.
- **AND** une valeur inconnue MUST s’afficher comme « Inconnu », et un zéro vérifié comme « 0 ».

#### Scenario: Compteurs près des logos de publication
- **GIVEN** un logo de publication Docker ou de paquets affiché dans le bloc Projet
- **WHEN** la projection Electric du projet fournit ou actualise le compteur associé
- **THEN** CAB MUST afficher la valeur entre parenthèses près du logo, en accord avec l’Overview.
- **AND** CAB MUST conserver le lien du logo et afficher « Inconnu » pour une valeur indisponible.

### Requirement: Compteurs vérifiables des faits de progression du projet

CAB MUST conserver dans `projects` les compteurs de publications d’images et
de paquets, de changes ouverts et archivés, ainsi que la source, la couverture,
la date et la révision des observations. Les publications d’images MUST être dédupliquées par cible, version et identité d’artefact.
Le compteur de paquets MUST compter chaque couple nom et version une seule fois, toutes forges confondues. CAB MUST distinguer
une couverture insuffisante de zéro publication ou zéro change ouvert.

#### Scenario: Alias et publication rejouée
- **WHEN** une image vérifiée est observée avec plusieurs alias ou lors d’un rejeu
- **THEN** une même publication prouvée ne compte qu’une fois.

#### Scenario: Source inaccessible
- **WHEN** l’inventaire est indisponible
- **THEN** CAB MUST exposer l’inconnue et ne MUST NOT traiter l’absence de preuve comme un compteur nul.

### Requirement: Réutilisation des reçus vérifiés de publication de paquets

CAB MUST rapprocher des inventaires les reçus de paquets dont le nom, la
version et l’empreinte sont vérifiés. CAB MUST conserver les preuves par
cible, paquet et version. Le total et le minimum vérifié MUST dédupliquer
par paquet et version, toutes forges confondues. L’observation MUST exposer
le minimum vérifié et les identités historiques sans cible corroborée. Un total dont
la couverture est incomplète MUST rester inconnu.

#### Scenario: Inventaire courant et preuve d’une publication retirée
- **GIVEN** deux preuves de la même publication et un reçu vérifié d’une ancienne publication encore rattachée à la cible
- **WHEN** CAB projette les publications du projet
- **THEN** la première publication ne compte qu’une fois et l’ancienne conserve sa place dans l’historique.

#### Scenario: Cible historique non rattachée
- **GIVEN** un reçu historique vérifié dont la cible ne peut être corroborée ni rapprochée d’une identité observée
- **WHEN** CAB calcule les compteurs
- **THEN** il expose le minimum vérifié et la preuve séparément et conserve le total exhaustif inconnu.

#### Scenario: Dépôt cible avec une branche déclarée
- **GIVEN** une branche de forge déclarée dans `project.env` et un reçu vérifié dont la signature couvre cette branche
- **WHEN** CAB observe le projet à partir du fichier source
- **THEN** la branche participe à la vérification de la signature et le reçu corroboré entre dans le minimum vérifié.

#### Scenario: Même paquet sur plusieurs forges et versions distinctes
- **GIVEN** le même paquet à la même version sur Forgejo et GitHub, et une seconde version publiée sur une seule forge
- **WHEN** CAB projette le compteur du projet
- **THEN** le compteur affiche deux paquets publiés distincts si les sources sont complètes.
- **AND** les preuves conservent les trois associations entre versions et destinations.

### Requirement: Rattachement attesté d’une signature de publication GitHub historique

CAB MUST permettre un rattachement administratif ciblé d’anciens reçus
vérifiés à un dépôt GitHub identifié. Il MUST vérifier l’identité du dépôt,
la signature commune, au moins deux ancrages de publication et les références
historiques des livraisons concernées. Il MUST conserver un reçu de preuve
distinct et intégrer exactement les identités attestées au compteur.

#### Scenario: Release conservée et paquet historique retiré
- **GIVEN** un reçu de paquet vérifié, deux ancrages concordants de la même signature et une release historique dont l’objet de tag d’origine est démontré
- **WHEN** l’administrateur demande le rattachement au dépôt vérifié
- **THEN** CAB enregistre l’association, conserve les reçus d’origine et compte la publication une seule fois.

#### Scenario: Identité insuffisante ou requête relue
- **WHEN** un ancrage, une signature, une référence ou le dépôt divergent
- **THEN** CAB MUST refuser l’écriture.
- **AND** un même identifiant MUST restituer son reçu enregistré si les paramètres sont identiques.

### Requirement: Vérification du portail installé pour les compteurs du projet

Le paquet Debian de CAB MUST servir ensemble le frontend de l’Overview et
le runtime qui projette les compteurs. Après installation, la version
active MUST permettre de vérifier l’affichage des quatre valeurs du projet.

#### Scenario: Installation après une publication Git
- **GIVEN** la révision qualifiée de l’Overview
- **WHEN** la livraison du paquet et son activation sont vérifiées
- **THEN** le portail servi permet d’ouvrir l’Overview sur un projet et d’y lire les quatre compteurs projetés.

### Requirement: Inventaire courant dédupliqué des artefacts du projet

CAB MUST projeter dans PostgreSQL et via Electric les totaux d’artefacts
encore disponibles sur les forges. Le bloc Projet et l’Overview MUST
afficher ces totaux. CAB MUST dédupliquer les paquets par nom et version et
les images Docker par digest. Si une source nécessaire est incomplète,
le total courant MUST être inconnu.

#### Scenario: Rétention sur une puis toutes les forges
- **GIVEN** un même paquet ou digest disponible sur deux forges
- **WHEN** la rétention le retire d’une forge, puis de la dernière
- **THEN** CAB MUST le compter une seule fois tant qu’une forge le rend disponible, puis le retirer du total après observation.
- **AND** CAB MUST conserver ses preuves et son compteur historiques.

### Requirement: Reçu du prévol TED en file

CAB MUST vérifier la réservation effective du passage avant le lancement d’une opération TED et reconnaître sa clé de déploiement corrélée. Si une opération encore en file est refusée parce que cette réservation a expiré ou ne couvre plus la demande, CAB MUST enregistrer un échec de prévol lié à son identité initiale et sans effet lancé. Une opération déjà déclenchée ou incertaine reste protégée par son propre reçu.

#### Scenario: Réservation TED encore valide

- **WHEN** la clé TED correspond au déploiement vérifié et à une réservation active du passage
- **THEN** le prévol du worker reconnaît la ressource et conserve les contrôles d’identité et d’exclusivité

#### Scenario: Réservation TED expirée avant lancement

- **WHEN** le worker traite une opération TED encore en attente et dont la réservation du passage est expirée
- **THEN** CAB enregistre un reçu terminal d’échec de prévol avec les identifiants et l’empreinte de la demande d’origine
- **AND** CAB ne lance pas cette commande et ne comptabilise aucune validation réussie

#### Scenario: Effet déjà lancé ou incertain

- **WHEN** une commande TED a été lancée ou que son résultat reste incertain
- **THEN** le parcours de refus avant lancement ne remplace ni son état, ni son reçu, ni ses protections

### Requirement: Reprise TED sous NV après mise à jour commune

CAB MUST permettre la reprise avant qualification d’un déploiement TED actif sous NV si l’hôte et les sources ont reçu la même version supérieure et que les empreintes des fichiers candidats sont intactes. CAB MUST vérifier l’ancienne empreinte et la conservation de la version courante. Un candidat de paquet déjà admis MUST être requalifiable sur la référence complète de son admission. CAB MUST vérifier séparément la version courante attendue pour la clôture.

#### Scenario: Nouvel état commun attesté

- **WHEN** la version de l’hôte et des sources est désormais la même et a été attestée par le RUN sous NV
- **THEN** CAB réconcilie la version du candidat TED actif en conservant les fichiers et leurs empreintes
- **AND** les contrôles du RUN doivent porter sur la nouvelle empreinte

#### Scenario: Source, version ou candidat divergent

- **WHEN** l’une de ces preuves manque ou que les fichiers candidats ont divergé
- **THEN** CAB conserve le candidat initial et refuse la reprise de version

#### Scenario: Moteur mis à jour avec un candidat de paquet déjà admis

- **WHEN** la copie privée, le manifeste d’admission, l’état attendu des fichiers et les preuves du RUN sont encore vérifiables
- **THEN** CAB MUST vérifier le payload complet de référence, l’identité et les droits des chemins, puis permettre la poursuite sur le même RUN avec des contrôles frais et les réservations applicables
- **AND** CAB MUST préserver l’admission et les reçus antérieurs, et bloquer la reprise en présence d’une divergence ou d’un effet indéterminé.

#### Scenario: Reprendre un report préservé sur une base Git attestée

- **WHEN** la version du paquet installé et celle des sources convergent après un report TED et le fichier de travail conserve les octets reportés
- **THEN** CAB MUST accepter la base du paquet si le même contenu est vérifié sur la base Git attestée du RUN au moment du report et sur sa base Git courante
- **AND** CAB MUST appliquer les contrôles d’identité, d’autorité, d’accès et de réservation existants puis exiger une qualification sur la nouvelle révision
- **AND** CAB MUST refuser cette voie si le fichier de travail ou l’une des preuves Git diverge.

### Requirement: Reprise de RUN assistée par le protocole CAB

CAB MUST exposer l’inspection, l’aperçu, l’application et le suivi d’une reprise du RUN courant. L’aperçu MUST lier l’action, l’état vérifié, les preuves et l’autorité applicable. CAB MUST revérifier ces éléments avant effet et conserver les intentions et reçus initiaux.

#### Scenario: Action déjà autorisée par le mandat
- **WHEN** la reprise reste dans le mandat et toutes les préconditions de l’aperçu sont satisfaites
- **THEN** CAB permet au codeur de l’appliquer sur le même RUN sans validation intermédiaire supplémentaire

#### Scenario: Décision réservée au développeur
- **WHEN** l’action étend le mandat ou exige un arbitrage sur les sources, la cible ou la version
- **THEN** CAB expose les effets exacts et exige la décision liée à l’aperçu courant avant toute mutation

#### Scenario: Réponse perdue ou observation devenue obsolète
- **WHEN** l’appel est répété avec le même identifiant et les mêmes entrées, ou l’état diverge depuis l’aperçu
- **THEN** CAB restitue le même reçu pour la répétition et refuse l’effet si l’aperçu est obsolète ou si les entrées diffèrent sous le même identifiant

### Requirement: Reprise d’une opération dont le lancement est exclu

CAB MUST constater un refus terminal de prévol lorsqu’une opération encore en file est devenue inadmissible et que l’absence de lancement est prouvée. Le reçu MUST préserver la demande et les preuves. Une tentative ultérieure MUST utiliser un reçu distinct et un passage autorisé. Un effet lancé dont l’issue demeure incertaine MUST rester protégé.

#### Scenario: Réservation expirée avant lancement
- **WHEN** une opération attend en file, que sa réservation a expiré et que CAB établit l’absence de lancement
- **THEN** CAB enregistre l’échec du prévol et permet au RUN de poursuivre sans succès de contrôle fabriqué

#### Scenario: Effet indéterminé
- **WHEN** CAB ne peut pas exclure le lancement ou établir son résultat
- **THEN** il expose la vérification requise, conserve l’intention et bloque toute répétition de l’effet

### Requirement: Publication d’un RUN direct parallèle du même chat

CAB MUST appliquer au worker de publication la même règle de rattachement que pour les opérations Git de session. Le worker MUST revérifier l’identité native et rattacher chaque intention et reçu au RUN exact.

#### Scenario: Deux RUNs directs rattachés au même chat
- **WHEN** la liaison native vérifiée autorise le RUN direct parallèle ciblé
- **THEN** le worker traite sa seule publication avec les réservations et preuves de ce RUN

#### Scenario: Autre identité ou autre périmètre
- **WHEN** le connecteur ne possède pas une liaison native admissible pour le RUN ciblé
- **THEN** CAB indique le motif et refuse le lancement de la publication

### Requirement: Réconciliation d’un bail expiré après une publication confirmée

CAB MUST permettre de terminer le passage lorsque la publication du même RUN est confirmée et que les preuves du commit, des références et des écritures couvertes concordent. La réconciliation MUST conserver l’expiration, les reçus de publication et les empreintes, puis libérer les seules protections prouvées.

#### Scenario: Journal publié avant validation du passage
- **WHEN** le bail du journal a expiré et que le reçu, le commit et l’empreinte du contenu publié concordent
- **THEN** CAB constate l’écriture déjà publiée et autorise la validation du passage sans créer un autre commit ou répéter l’envoi

#### Scenario: Preuve de publication contradictoire
- **WHEN** le contenu publié ou les références divergent de la preuve attendue
- **THEN** CAB conserve les reçus et expose l’écart avant toute restitution fondée sur ces preuves

#### Scenario: Reprise après livraison intermédiaire

- **WHEN** la tête du projet a avancé par une livraison attestée après l’expiration du bail Changelog d’un autre RUN à version conservée
- **THEN** CAB MUST vérifier l’ancienne empreinte du brouillon, la référence livrée et la conservation des deux historiques
- **AND** CAB MUST conserver le reçu d’expiration et permettre au même RUN de reprendre sur la version attestée et une nouvelle tentative
- **AND** le RUN MUST requalifier ses preuves avant de valider le journal rapproché

#### Scenario: Requalifier un déploiement Web déjà reporté

- **WHEN** un RUN TED repris sur preuves présente une nouvelle génération Web servie par le consommateur déclaré
- **THEN** CAB MUST vérifier les fichiers sources reportés et reproduire en atelier une génération dont l’empreinte correspond au service actif
- **AND** CAB MUST contrôler cette génération par le témoin HTTP avant la requalification
- **AND** CAB MUST refuser toute preuve contradictoire sans réémettre le déploiement ni le retrait d’une archive

### Requirement: Association des commits Git aux changes OpenSpec

CAB MUST enregistrer l’identifiant stable du change dans un trailer Git `OpenSpec-Change` pour chaque nouveau commit CAB associé à un change. Le sujet et les règles de tag MUST conserver leur comportement. L’historique local MUST afficher le change après le sujet et permettre sa recherche par identifiant.

#### Scenario: Commit de session associé

- **WHEN** CAB crée un commit de session avec ou sans tag pour un change rattaché, quel que soit le prompt, le mandat ou l’état d’archivage
- **THEN** le commit porte l’identifiant OpenSpec du change rattaché et conserve son sujet.

#### Scenario: Commit manuel associé

- **WHEN** le développeur choisit un change du projet dans le formulaire CAB de commit local
- **THEN** le commit porte l’identifiant choisi et conserve le sujet sélectionné selon les règles de commit local.

#### Scenario: Commit sans association

- **WHEN** CAB crée un commit sans change rattaché ou l’historique lit un commit sans trailer OpenSpec
- **THEN** aucun identifiant de change n’est ajouté à la ligne de ce commit.

#### Scenario: Recherche dans l’historique

- **WHEN** le développeur filtre l’historique par identifiant de change
- **THEN** les commits portant cet identifiant peuvent être retrouvés.

### Requirement: Visibilité des branches privées dans l’historique Git

Dans la liste des commits, CAB MUST afficher exclusivement les tags Git comme décorations. CAB MUST masquer les branches, HEAD et les autres références, dont les références internes CAB. La consultation MUST préserver les références Git.

#### Scenario: Afficher un commit portant une branche privée CAB

- **WHEN** un commit porte des tags ainsi que des références de branche ou des références internes
- **THEN** CAB affiche seulement les tags dans la colonne de décoration avant le sujet
- **AND** CAB affiche le sujet suivi de ` | ` puis de l’identifiant du change lorsqu’un trailer `OpenSpec-Change` est présent

#### Scenario: Commit sans tag

- **WHEN** un commit ne porte aucun tag
- **THEN** CAB omet la colonne des décorations et son séparateur
- **AND** CAB conserve le sujet et l’identifiant de change disponible ainsi que la recherche par cet identifiant

### Requirement: Épinglage personnel des sessions
CAB MUST permettre à un compte authentifié d’épingler ou de désépingler tout
RUN visible, ouvert ou archivé. L’état MUST être enregistré par compte dans
la table PostgreSQL runs et MUST être conservé lors de l’archivage du RUN.
Electric MUST diffuser à chaque compte uniquement ses épingles de projets
autorisés. Les demandes de modification MUST respecter cette même portée.

#### Scenario: Présentation et accessibilité de l’étoile
- **WHEN** un compte consulte Ouvertes, Archivées ou Épinglées
- **THEN** les tableaux MUST afficher une colonne resserrée avec une étoile jaune pour seul en-tête visible
- **AND** l’étoile de chaque ligne MUST être noire et blanche au repos et jaune comme l’en-tête quand la session est épinglée
- **AND** l’étoile de ligne MUST mesurer un pixel de moins que celle de l’en-tête et le bouton MUST exposer son nom et son état

#### Scenario: Épingler une session
- **WHEN** le compte active l’étoile d’une session ouverte ou archivée
- **THEN** les vues globale et projet affichent l’étoile jaune pour ce compte
- **AND** Electric actualise son état sans rechargement
- **AND** l’épingle reste visible après rechargement ou archivage du RUN

#### Scenario: Consulter les épingles
- **WHEN** le compte ouvre Épinglées
- **THEN** seules ses sessions épinglées autorisées et correspondant à la portée de la vue sont affichées, ouvertes et archivées ensemble
- **AND** la recherche et la pagination portent sur cette sélection
- **WHEN** le compte désépingle une session
- **THEN** elle disparaît de cet onglet
- **AND** l’état des épingles des autres comptes reste inchangé

### Requirement: Initialisation des dépôts de projet sur les forges

CAB MUST distinguer sur les cartes GitHub, Forgejo et GitLab un dépôt absent, un dépôt existant sans références, un dépôt contenant des références et un état non vérifiable. CAB MUST utiliser les identifiants configurés et expliquer les problèmes de namespace, de droits ou de visibilité sans divulguer le jeton ni les réponses brutes.

#### Scenario: Absence ambiguë

- **WHEN** la lecture renvoie HTTP 404 et que la visibilité sur les dépôts privés du namespace ne peut pas être attestée
- **THEN** CAB affiche un état non vérifiable et demande de vérifier le namespace, le jeton et ses droits.

#### Scenario: Premier commit local

- **WHEN** CAB vient de créer le premier commit Git local d’un projet
- **THEN** CAB tente de créer en privé, via les APIs officielles, les dépôts des forges configurées dont l’absence est établie, sans README, licence ni commit généré.
- **AND** CAB restitue les résultats des forges séparément du succès du commit et n’envoie aucune référence Git.

#### Scenario: Dépôt déjà présent ou premier commit non réalisé

- **WHEN** le dépôt existe déjà, son existence reste non vérifiable ou le commit local n’a pas été créé
- **THEN** CAB ne lance aucune création pour ce dépôt.

### Requirement: Premier envoi de l’historique sur une forge

Dans le prévol Git local vers forge distante, CAB MUST afficher le SHA intégral présenté, la branche cible, les tags concernés et la visibilité pour un premier envoi. CAB MUST utiliser une confirmation liée à cet aperçu.

#### Scenario: Dépôt absent ou vide

- **WHEN** l’administrateur confirme « Créer le dépôt et effectuer le premier push » après preuve d’absence, ou le premier push d’un dépôt déjà vide
- **THEN** CAB crée le dépôt vide si nécessaire, vérifie son identité et son état puis envoie exactement le commit et les tags confirmés.

#### Scenario: Dépôt alimenté

- **WHEN** CAB constate que le dépôt contient des références
- **THEN** CAB conserve le parcours de synchronisation et ses protections.

#### Scenario: Divergence locale ou distante

- **WHEN** le SHA local, les tags présentés ou les références distantes observées changent après l’aperçu et avant l’envoi
- **THEN** CAB refuse l’aperçu et demande une nouvelle observation.
- **AND** la transaction distante protège la création de la branche et des tags envoyés contre les mises à jour concurrentes.

#### Scenario: Reprise sur le même dépôt

- **WHEN** la création est confirmée mais le premier push échoue
- **THEN** CAB conserve l’identité du dépôt et reprend au push après une observation admissible.

#### Scenario: Réponse perdue ou état final divergent

- **WHEN** une création ou un premier push a un résultat incertain
- **THEN** CAB conserve le reçu séparant la création, le push et la vérification des références et réconcilie le résultat avant une nouvelle mutation.

### Requirement: Progression réelle dans les tableaux Sessions

Dans les vues globale et par projet, les onglets Ouvertes, Archivées et Épinglées MUST présenter dans la colonne Étapes validées le nombre d’étapes validées et le dénominateur sur la première ligne, puis la dernière étape jouée sur la deuxième. CAB MUST fournir les mêmes données dans la lecture initiale et via Electric. Un décompte historique impossible à établir MUST apparaître comme non renseigné.

#### Scenario: Lecture et actualisation du compteur

- **WHEN** CAB enregistre la première validation d’une étape distincte
- **THEN** la première ligne est actualisée via Electric sans rechargement et la deuxième ligne indique la dernière étape jouée.

#### Scenario: Recalcul d’une étape dispensée dans un RUN clôturé

- **GIVEN** un RUN clôturé dont une étape dispensée a été validée sur preuve native
- **WHEN** CAB recalcule la projection historique
- **THEN** le passage validé est crédité dans Sessions et via Electric
- **AND** les états, reçus de clôture et épingles personnelles existantes sont conservés.

### Requirement: Épingle automatique des archives incomplètes
Lors de la création d’une archive de session au décompte vérifiable inférieur au dénominateur, CAB MUST créer une épingle personnelle pour le propriétaire dans la même transaction. CAB MUST appliquer cette règle aux archives vérifiables lors de la première reprise historique et conserver les autres épingles personnelles.

#### Scenario: Archivage d’un RUN partiel
- **WHEN** le RUN est archivé avec dix étapes terminées sur douze
- **THEN** il apparaît avec une étoile active dans Archivées et dans Épinglées pour son propriétaire.

#### Scenario: Désépinglage après archivage
- **WHEN** le propriétaire désépingle une archive incomplète
- **THEN** la relecture du reçu d’archivage conserve ce choix.

### Requirement: Compatibilité de publication Docker GitLab par plateforme

CAB MUST activer la compatibilité de publication Docker exclusivement sur GitLab lorsque la version du serveur est strictement inférieure à 19.6, que la version BuildKit liée à l’image qualifiée est au moins 0.32.0 et que l’index source contient une attestation au format artefact OCI avec un sujet qui référence un manifeste de plateforme de cet index.

#### Scenario: Une condition est fausse ou non vérifiable

- **WHEN** la version GitLab, la version BuildKit liée au build ou l’attestation ne satisfait pas le prévol, ou quand sa preuve est indisponible
- **THEN** CAB conserve le parcours de publication standard et indique la condition dans le prévol.

#### Scenario: Builder confirmé pour l’image

- **WHEN** CAB a établi que le build de l’image a utilisé le BuildKit embarqué de Docker Engine
- **THEN** un moteur de build en version 29.7 ou ultérieure prouve le seuil BuildKit.
- **AND WHEN** le builder est externe
- **THEN** CAB vérifie la version propre du builder qui a produit l’image.

#### Scenario: Publication du manifeste d’une plateforme

- **WHEN** les trois conditions sont vérifiées et que l’index contient une plateforme de publication unique
- **THEN** CAB vérifie la disponibilité de `docker image push --platform` côté client et moteur avant tout envoi et refuse le push si elle est indisponible.
- **AND THEN** CAB publie le manifeste existant, préserve l’image locale et ses attestations, et confirme chaque tag attendu par le digest exact du manifeste original.
- **AND THEN** CAB conserve dans le reçu les versions observées, le digest de l’index source, la plateforme, le digest publié et le motif d’activation.

#### Scenario: Index contenant plusieurs plateformes

- **WHEN** les trois conditions sont vérifiées et que l’index contient plusieurs plateformes de publication
- **THEN** CAB exige une décision explicite avant toute publication limitée à une plateforme.

#### Scenario: Reprise limitée à GitLab après un résultat incertain

- **WHEN** une reprise GitLab est demandée après un push au résultat incertain
- **THEN** CAB réconcilie le même reçu sur les preuves du registre GitLab avant d’admettre une nouvelle demande ciblée.
- **AND THEN** une observation divergente ou insuffisante conserve la protection du reçu et CAB préserve les publications Forgejo et GitHub.

#### Scenario: Build historique dont le moteur embarqué est encore attestable

- **WHEN** le reçu de construction ne porte pas la preuve du builder
- **THEN** CAB peut retenir une observation Buildx native dont le résultat contient le digest exact de l’index source, si le record est terminé et se rattache sans interruption au même moteur embarquant BuildKit depuis ce build.
- **AND THEN** CAB conserve la référence, l’identité et les versions observées avec la qualification, puis exige les autres preuves du mode GitLab.
- **AND THEN** CAB conserve le parcours standard si la preuve historique est absente ou divergente. Un builder externe exige une preuve propre de version liée à ce build.

### Requirement: Lecture de télémétrie après déplacement du journal Codex

Le collecteur de télémétrie MUST rechercher le SID exact dans l’index du compte lorsque le fichier lié manque. Il MUST vérifier le propriétaire, le SID, la racine applicable et la continuité de la source avant de lire le journal retrouvé. La vérification MUST laisser la liaison native et l’historique des reçus intacts.

#### Scenario: Journal déplacé vers les archives

- **WHEN** l’index désigne un nouveau chemin pour le SID et que le fichier vérifié conserve son identité
- **THEN** CAB relit les observations du journal archivé.

#### Scenario: Continuité non démontrée

- **WHEN** le journal est introuvable, diverge ou a changé d’identité sans preuve suffisante
- **THEN** la projection conserve une source indisponible et CAB expose le motif applicable.

### Requirement: Recalcul des dispenses historiques

CAB MUST recalculer les projections historiques des RUN à partir des dispenses finales attestées et des dispenses explicites de leur profil. CAB MUST conserver les états, reçus de clôture et épingles personnelles. La lecture initiale et Electric MUST exposer la projection recalculée.

#### Scenario: Deux profils dans le même projet

- **WHEN** CAB recalcule un RUN ayant validé une dispense finale de Publication et un RUN de revalidation dont les cinq étapes requises sont validées
- **THEN** chaque projection reflète ses propres dispenses, avec un seul crédit par étape et sans ouverture de nouveau RUN.

### Requirement: Réactualisation guidée d’une session CAB

CAB MUST vérifier dans l’ordre le rattachement natif, les étapes, la durée, le coût, les tâches du change, la réconciliation Git et l’archivabilité du RUN sélectionné. CAB MUST réutiliser les preuves et projections applicables et signaler les données manquantes.

#### Scenario: Consulter les résultats

- **WHEN** le développeur clique sur Réactualiser
- **THEN** l’Overview présente chaque contrôle au fil de son résultat avec une coche, un avertissement ou une croix et un commentaire de trois mots au plus
- **AND** le commentaire ouvre un Overview de détail
- **AND** chaque Overview comporte un bouton OK.

#### Scenario: Identité et déclaration d’un échec

- **WHEN** la réactualisation affiche les contrôles du RUN
- **THEN** l’Overview affiche le change et la session de codage
- **AND** le bouton de déclaration CCAB apparaît seulement si un contrôle porte une croix rouge
- **AND** la déclaration au registre exige une confirmation explicite et reprend les preuves du RUN.

### Requirement: Réconciliation vérifiée d’un index de RUN clôturé

CAB MUST libérer un index ouvert d’un RUN clôturé seulement après rapprochement de ses écritures avec une livraison attestée ou la copie locale préservée, et après vérification de l’identité et de l’intégrité de l’index. CAB MUST conserver l’instantané et un reçu idempotent. Une divergence ou un effet incertain MUST bloquer cette réconciliation.

#### Scenario: Écritures présentes dans la publication

- **WHEN** CAB vérifie qu’une livraison attestée contient les écritures de l’index, y compris les déplacements vers l’archive du change
- **THEN** CAB enregistre la libération et réévalue l’archivabilité
- **AND** l’archivage reste une action distincte.

#### Scenario: Reprise automatique et archivage autorisé

- **WHEN** la clôture est attestée et les écritures du RUN sont vérifiables
- **THEN** CAB MUST reprendre la restitution sur le même index et en conserver le reçu, y compris après redémarrage
- **AND** CAB MUST poursuivre sur l’archivage de session si la politique l’autorise
- **AND** CAB MUST exposer l’opération en attente et son motif si une protection empêche la progression
- **AND** le LLM MUST utiliser les reçus CAB et poursuivre la reprise autorisée sans demander de confirmation intermédiaire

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

### Requirement: Raccourcis vers les changes depuis les spécifications du projet

La ligne « Spécifications » du bloc Projet MUST afficher après le logo,
lorsqu’il est présent, les compteurs courants des changes ouverts et
archivés du projet au format `(ouverts / archivés)`.

#### Scenario: Destination d’un compteur connu

- **GIVEN** le logo de l’outil de spécification est affiché et le compteur est connu, y compris une valeur de zéro
- **WHEN** l’utilisateur active le premier ou le second compteur
- **THEN** CAB MUST ouvrir le tableau des changes du même projet sur l’onglet « Ouverts » ou « Archivés » respectivement

#### Scenario: Compteur inconnu ou logo absent

- **WHEN** un compteur du projet est inconnu
- **THEN** CAB MUST afficher « Inconnu » à sa position
- **AND** CAB MUST omettre le couple de compteurs si aucun logo de spécification n’est affiché

### Requirement: Apparence de l’accueil Agents

L’accueil `/agents` MUST présenter le menu latéral « Agents » et trois cartes dans l’ordre Codex, Codex CLI, OpenCode. La grille MUST s’adapter à la largeur disponible. Les noms et les indicateurs visuels d’installation, d’activité et de connexion MCP MUST refléter les états observés.

#### Scenario: Accueil dépourvu de titre de corps redondant

- **WHEN** la route `/agents` est affichée
- **THEN** le corps de page MUST commencer par les cartes après la navigation Agents, sans titre principal « Agents »
- **AND** le menu latéral MUST afficher son intitulé « Agents » et les trois accès aux fiches.

#### Scenario: Cartes synthétiques et responsive

- **WHEN** l’accueil présente les agents à une largeur de bureau ou de mobile
- **THEN** chaque carte MUST garder le nom, les versions et les états disponibles, avec le nom en vert si l’agent est installé et en rouge sinon
- **AND** les cartes MUST s’adapter à leur conteneur et réserver les lignes « Binaire », « Connecteur MCP » et « Configurations MCP » aux fiches individuelles.

#### Scenario: Titres des autres vues Agents

- **WHEN** une fiche individuelle ou la vue Administration Agents est affichée
- **THEN** son titre de corps MUST rester visible, avec le nom de l’agent pour une fiche et « Agents » pour la vue Administration.

### Requirement: Lot et horodatage des sessions

CAB MUST conserver par RUN dans PostgreSQL le code de lot attesté du change associé et fournir la même valeur à l’API et via Electric dans les deux vues et les trois onglets. Le code est lu depuis le premier titre de niveau 1 hors bloc de code de la source de change observée. Sans code attesté, la cellule MUST rester vide.

#### Scenario: Nouveau lot attesté ou reprise historique

- **WHEN** la source corrélée du change atteste un code
- **THEN** CAB projette le code pour ce RUN et actualise la cellule Lot sans rechargement
- **AND** une autre session ou un autre RUN de la même session conserve son propre code.

#### Scenario: Date et heure dans les tableaux

- **WHEN** une session ouverte ou archivée apparaît dans un onglet Sessions
- **THEN** Horodatage affiche la date sur la première ligne, puis l’heure avec les secondes sur la deuxième, au format français et dans le fuseau du navigateur
- **AND** l’horodatage est celui de l’archivage pour une session archivée et celui de l’actualisation pour une session ouverte, y compris dans Épinglées.

### Requirement: Variables de publication du modèle CODING_RULES.md

La fiche CODING_RULES.md MUST réserver la moitié de la hauteur utile du panneau Markdown de section et permettre son défilement vertical en cas de débordement. Elle MUST afficher le libellé « Variables de publication » à gauche et une liste éditable à droite dans les sections Bash, HTML et CSS, JavaScript, PostgreSQL et Python. L’édition MUST rester réservée aux administrateurs.

#### Scenario: Consulter une section de langage

- **WHEN** un utilisateur ouvre une section de langage de CODING_RULES.md
- **THEN** le panneau garde le titre Markdown source et affiche un ascenseur vertical si le contenu dépasse
- **AND** le champ de publication affiche les valeurs de cette section, initialement Bash, CSS,HTML, JavaScript,TypeScript, PostgreSQL et Python pour leurs sections respectives
- **AND** la vue d’édition du document intégral reste accessible.

#### Scenario: Enregistrer les variables

- **WHEN** un administrateur saisit les variables de publication séparées par des virgules et enregistre le modèle
- **THEN** CAB enregistre les listes et le Markdown dans la même transaction PostgreSQL sur la ligne de CODING_RULES.md
- **AND** les valeurs saisies, y compris une liste vidée, restent disponibles au rechargement
- **AND** en l’absence de ligne, le premier enregistrement reprend le Markdown personnalisé déjà visible.

#### Scenario: Révision concurrente ou écriture non autorisée

- **WHEN** une écriture est demandée avec une révision périmée ou sans droit d’administration
- **THEN** CAB refuse la requête sans modifier le modèle
- **AND** l’éditeur conserve le brouillon en cas de conflit.

### Requirement: Vérification des charges utiles du paquet installé après réconciliation TED

La finalisation locale CABU MUST vérifier l'empreinte Python et l'empreinte Web réellement installées contre le manifeste du paquet avant d'attester la réussite. Le paquet de réconciliation MUST provenir des sources reportées et conserver les migrations déjà appliquées. La preuve de livraison du paquet, le résultat de migration et le reçu d'installation MUST rester corrélables.

#### Scenario: Installation conforme au manifeste

- **WHEN** les contrôles du service, de version, de migration et des charges utiles installées réussissent
- **THEN** CABU atteste la génération installée et enregistre les deux empreintes vérifiées

#### Scenario: Installation partielle ou preuve de contenu divergente

- **WHEN** la version est annoncée mais une charge utile installée manque ou diverge du manifeste
- **THEN** CABU refuse de confirmer la réconciliation

#### Scenario: Migration TED à conserver

- **WHEN** la génération active reportée comprend une migration déjà appliquée
- **THEN** la réconciliation utilise un paquet portant cette migration et vérifie son maintien dans le service après installation

### Requirement: Tableau du catalogue des modèles de projet

Sur `/templates`, CAB MUST afficher les fichiers modèles de la racine du dossier distribué et le DEVOPS.md généré, dans l’ordre du menu latéral. Le tableau MUST présenter Nom, Révision, Version, Mots, Tokens, Horodatage et Actions, avec un tiret pour les versions absentes. Le nom MUST ouvrir la fiche sur une seule ligne, dans une colonne ajustée au plus long nom. Les licences et leur page MUST être exclues du tableau.

#### Scenario: Consulter la liste des modèles

- **WHEN** un utilisateur authentifié ouvre l’accueil des modèles
- **THEN** les noms ouvrent leurs fiches, dans l’ordre du menu
- **AND** la révision reprend la présentation des Prompts avec une empreinte complète au survol
- **AND** la version existante est affichée telle qu’elle est déclarée
- **AND** les mots et tokens estimés suivent les conventions des Mandats
- **AND** la dernière modification connue suit la présentation des Sessions

### Requirement: Édition depuis le catalogue de modèles

Pour chacun des modèles éditables AGENTS.md, CODING_RULES.md et .gitignore, CAB MUST afficher aux administrateurs deux actions sous forme d’icônes avec libellés accessibles, qui ouvrent chacune un overview depuis le tableau.

#### Scenario: Éditer les métadonnées

- **WHEN** un administrateur ouvre Éditer les métadonnées et enregistre une version valide
- **THEN** CAB enregistre la version dans le document sous forme de déclaration Markdown ou de commentaire pour `.gitignore`
- **AND** les autres métadonnées de l’overview restent consultables en lecture seule

#### Scenario: Éditer le document intégral

- **WHEN** un administrateur active Éditer dans le tableau
- **THEN** CAB ouvre l’éditeur du document intégral dans un overview
- **AND** les variables de publication existantes de `CODING_RULES.md` sont préservées

#### Scenario: Conflit de révision et accès en écriture

- **WHEN** une écriture administrative utilise une révision devenue obsolète
- **THEN** CAB refuse l’écriture et conserve le brouillon dans l’overview
- **AND** un compte authentifié sans droit d’administration ne voit pas ces actions et ne peut pas écrire par l’API

### Requirement: Projection PostgreSQL et diffusion Electric du catalogue des modèles

CAB MUST conserver les données du catalogue dans la table PostgreSQL des modèles et diffuser les seules colonnes destinées à l’affichage dans une projection PostgreSQL reconstruisible, alimentée dans la même transaction et publiée par un flux Electric authentifié. La migration MUST être additive et réversible, avec conservation du contenu et des personnalisations existants.

#### Scenario: Actualisation entre deux onglets

- **WHEN** un administrateur enregistre une version ou modifie le contenu
- **THEN** un autre onglet ouvert sur le catalogue reçoit sans rechargement la nouvelle révision, la version, les compteurs et l’horodatage correspondants
- **AND** le flux ne contient ni le contenu source ni les variables de publication

#### Scenario: Retour après alimentation du catalogue

- **WHEN** la migration est annulée après initialisation et mise à jour du catalogue
- **THEN** les données dérivées et leur publication sont retirées
- **AND** les documents et personnalisations de la version précédente restent exploitables

### Requirement: Export des modèles de projet

CAB MUST proposer l’export des modèles à l’administrateur. La case Modèles MUST suivre Mandats dans le formulaire d’export. Le champ de destination dédié MUST apparaître sous le libellé « Dossier de destination des Modèles ». Une liste déroulante MUST proposer « Tous les modèles » et chacun des sept fichiers exportables. CAB MUST exclure LICENSE du sélecteur et refuser son export.

#### Scenario: Exporter un modèle

- **WHEN** l’administrateur sélectionne Modèles et choisit un document dans la liste
- **THEN** l’aperçu et l’application concernent uniquement ce document pour cette famille

#### Scenario: Exporter tous les modèles

- **WHEN** l’administrateur sélectionne « Tous les modèles »
- **THEN** CAB planifie l’export de AGENTS.md, BUILD.md, CODING_RULES.md, DEVOPS.md, README.md, TECHNICAL.md et .gitignore selon les différences de destination
- **AND** CAB utilise le texte courant des modèles personnalisés et le contenu initial des autres modèles
- **AND** l’export ne contient pas LICENSE

#### Scenario: Demande directe de licence

- **WHEN** une demande d’export sélectionne LICENSE
- **THEN** CAB refuse la demande avant toute écriture

### Requirement: Catalogue des licences Forgejo
CAB MUST fournir un fichier Markdown versionné par licence dans `integrations/templates/licences/` et le distribuer dans le paquet. Le catalogue et les textes MUST être accessibles via l’API authentifiée. La projection reconstruisible `licence` MUST stocker une ligne par identifiant avec une catégorie, les métadonnées attestées et les compteurs du Markdown.

#### Scenario: Affichage de la liste des licences
- **WHEN** l’utilisateur ouvre la fiche Licences ou une sous-page
- **THEN** le menu horizontal propose une icône d’accueil suivie des liens Conditions, Contenus, Copyleft, Domaine Public, Données, Matériel, Permissives et Polices vers leurs sous-pages
- **AND** l’icône d’accueil renvoie à `/templates/licenses`, qui affiche le tableau complet, y compris les licences à classer
- **AND** le tableau reprend la typographie des Sessions et affiche Nom, Version, Année, Mot, Token et Site
- **AND** la catégorie sélectionnée filtre les lignes depuis les catégories stockées sans colonne visible supplémentaire
- **AND** le champ Rechercher au niveau du titre filtre les noms de la sous-page et la liste est triée par nom puis paginée

#### Scenario: Consultation d’une licence
- **WHEN** l’utilisateur active le nom d’une licence au clavier ou à la souris
- **THEN** un overview charge et affiche le Markdown intégral en lecture seule
- **AND** la fermeture restitue le focus au nom sélectionné
- **AND** la colonne Site ouvre le site officiel, à défaut un article Wikipédia vérifié ou la fiche d’un référentiel de licences reconnu
- **AND** une donnée non attestée s’affiche par un tiret et le nombre de tokens est indiqué comme une estimation

#### Scenario: Reconstruire la projection de licences
- **WHEN** CAB initialise ou resynchronise le catalogue fourni
- **THEN** la table `licence` reflète les fichiers et métadonnées de la version courante sans doublon
- **AND** une lecture concurrente ne reçoit pas un lot partiellement synchronisé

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

### Requirement: Empreinte du fichier de licence

La projection PostgreSQL `licence` MUST enregistrer le SHA-256 des octets de chaque fichier Markdown fourni. La resynchronisation MUST détecter une modification à taille et date de fichier identiques. Les compteurs et l’empreinte MUST provenir du même contenu. La projection MUST conserver la cohérence du lot si une lecture ou une synchronisation concurrente échoue.

#### Scenario: Modifier un fichier de licence

- **GIVEN** la ligne de la licence possède une empreinte initiale
- **WHEN** les octets du fichier changent et que CAB resynchronise le catalogue
- **THEN** l’empreinte persistée correspond au nouveau fichier, même si sa taille et son horodatage sont identiques

#### Scenario: Corriger une métadonnée

- **WHEN** seules les métadonnées versionnées sont corrigées
- **THEN** CAB actualise la projection et conserve l’empreinte du fichier

### Requirement: Provenance historique des licences

CAB MUST documenter la source des années, périodes et versions ajoutées pour une variante. CAB MUST distinguer l’année d’origine de la première attestation disponible. CAB MUST afficher la version officielle attestée indépendamment du numéro du logiciel et du numéro de répertoire de licences.

#### Scenario: Présenter l’origine ou une attestation

- **WHEN** une source identifie l’année d’origine ou une période d’origine pour la licence
- **THEN** le tableau l’affiche dans la colonne Année
- **AND** lorsque seule une première attestation est documentée, le tableau la présente en tant que telle

### Requirement: Hauteur de lecture de la licence

L’overview en lecture seule MUST employer la largeur et la hauteur disponibles de la fenêtre, à la marge du dialogue près. La zone de contenu MUST remplir l’espace restant entre le titre et la commande de fermeture. Les textes longs MUST défiler dans cette zone.

#### Scenario: Lire une licence longue

- **WHEN** l’utilisateur ouvre une licence longue sur une fenêtre étroite ou large
- **THEN** il peut faire défiler le texte jusqu’à la fin et accéder à Fermer
- **AND** Échap et Fermer rendent le focus à la licence sélectionnée

### Requirement: Licences du projet

CAB MUST permettre à un administrateur de sélectionner plusieurs identifiants du catalogue PostgreSQL `licence` dans le champ `PROJECT_LICENCE`. CAB MUST afficher les licences effectives dans la dernière ligne du bloc Configuration, après l’État, et rendre chaque licence activable au clavier et à la souris.

#### Scenario: Modifier les licences du projet

- **WHEN** un administrateur ouvre l’overview d’édition du bloc Configuration
- **THEN** le champ `PROJECT_LICENCE` présente toutes les licences du catalogue, y compris les licences sans catégorie
- **AND** il partage la ligne de `PROJECT_PATH` lorsque la largeur permet deux colonnes
- **AND** CAB MUST enregistrer les identifiants explicites comme une liste séparée par des virgules dans `project.env` et synchroniser les métadonnées publiques
- **AND** CAB MUST refuser un choix inconnu avant toute écriture du fichier.

#### Scenario: Appliquer la préférence globale

- **WHEN** `PROJECT_LICENCE` est absente ou vide
- **THEN** CAB MUST afficher la valeur courante de la préférence globale administrée
- **AND** la lecture MUST préserver la configuration du projet.

#### Scenario: Consulter la licence depuis le bloc Projet

- **WHEN** un lecteur du projet active une licence dans la colonne de droite du bloc Configuration
- **THEN** CAB MUST ouvrir son texte intégral dans l’overview pleine page du catalogue
- **AND** CAB MUST rendre le focus à la licence activée à la fermeture.

### Requirement: Réconciliation d’une indexation statistique devenue obsolète

CAB MUST permettre à un administrateur local de prévisualiser et réconcilier un verrou détenu par un ancien travail d’indexation de rapport arrêté et incertain lorsqu’une livraison ultérieure liée au RUN de clôture atteste le contenu courant.

#### Scenario: Livraison postérieure attestée et rapports concordants

- **GIVEN** la clôture validée attend le verrou d’un job `UNKNOWN` arrêté, dont le travail incertain est limité à l’indexation globale
- **AND** la livraison ultérieure du même RUN est complète et attestée
- **WHEN** les rapports global et archivé concordent dans le dossier, l’index partagé, HEAD et le commit livré
- **THEN** l’aperçu restitue une empreinte et les preuves observées sans effet
- **AND** la décision administrative relit les preuves sous les verrous CAB et Git, consigne le reçu incertain et libère ce seul verrou
- **AND** la clôture statistique peut reprendre en conservant la livraison et les effets distants acquis

#### Scenario: Preuve insuffisante ou intention divergente

- **WHEN** un écrivain vit, les rapports divergent, la livraison postérieure manque, l’aperçu est périmé ou la demande stable désigne une autre intention
- **THEN** CAB refuse la décision et préserve le verrou et les reçus
- **AND** une demande identique déjà admise restitue le même reçu de réconciliation

#### Scenario: Rapport de blocage déplacé dans l’archive livrée

- **GIVEN** le seul effet incertain d’un job SGS arrêté vise le rapport de blocage de l’ancien dossier actif du change
- **WHEN** la livraison ultérieure attestée et le dépôt attestent l’absence de cet ancien chemin
- **AND** le rapport archivé concorde avec le reçu sur disque, dans l’index, dans HEAD et dans le commit livré
- **THEN** CAB MUST permettre la réconciliation administrative sans réécrire le job ni refaire l’indexation
- **AND** CAB MUST préserver la livraison et la clôture reprend selon ses preuves habituelles.

### Requirement: Activation des forges par projet

CAB MUST conserver un réglage d’activation pour chaque forge distante du projet. Une forge à 0 MUST être exclue des opérations distantes et de la projection des observations courantes. Les paramètres et les reçus historiques MUST rester disponibles.

#### Scenario: Désactivation d’une forge configurée

- **WHEN** un administrateur enregistre le réglage 0 dans l’éditeur de sa forge
- **THEN** les opérations automatiques et manuelles MUST omettre cette forge ou refuser une demande qui la cible directement avant tout accès distant.
- **AND** les autres forges actives du projet restent utilisables.

#### Scenario: Activation avec une configuration invalide

- **WHEN** l’administrateur demande l’activation d’une forge dont les paramètres ou l’accès ne peuvent être validés
- **THEN** la forge MUST rester à 0 et l’éditeur MUST indiquer que la demande n’a pas activé la forge.

#### Scenario: Configuration antérieure

- **WHEN** une forge utilisable n’a pas de réglage d’activation enregistré
- **THEN** CAB MUST conserver son état actif jusqu’à une désactivation ou à la constatation d’une configuration invalide.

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

#### Scenario: Présenter les bases déclarées par instance PostgreSQL

- **WHEN** CAB génère le modèle général
- **THEN** la section PostgreSQL Serveur présente les bases connectables dont le drapeau Devops est actif et dont l’instance est en ligne
- **AND** elle indique la version et l’adresse observées ainsi que les cinq noms de variables par base
- **AND** elle regroupe les bases par instance et insère une ligne vide entre les groupes de deux instances
- **AND** la section est omise lorsque l’inventaire est vide

### Requirement: Copies documentaires des projets

CAB MUST reconstruire DEVOPS.md sous l’identité du projet, en prenant le modèle général courant puis en l’enrichissant avec les données propres au projet. La génération n’ajoute ni Notes locales, ni historique, ni sauvegarde. Les squelettes BUILD.md, DEVELOPMENT_MAP.md, PROJECT.md, README.md et TECHNICAL.md MUST rester sans version de modèle. Une écriture prise en charge par CAB de ces squelettes édités MUST inscrire PROJECT_VERSION lorsqu’il est disponible.

#### Scenario: Copier le relevé manquant

- **WHEN** un projet admissible ne possède pas de fichier DEVOPS.md et que le modèle validé est disponible
- **THEN** CAB crée atomiquement le relevé personnalisé
- **AND** CAB conserve le SHA-256 de son résultat dans la table PostgreSQL des projets et le SHA-256 exact du modèle utilisé

#### Scenario: Éditer un document de projet

- **WHEN** un document issu d’un des cinq squelettes est édité dans le projet par un parcours CAB et que sa version de projet est valide
- **THEN** le document édité porte cette version et le squelette fourni reste sans version

#### Scenario: Utiliser une référence et inventorier le projet

- **WHEN** le modèle DEVOPS.md générique ou une entrée des inventaires locaux change
- **THEN** CAB régénère sans intervention les relevés des projets concernés
- **AND** CAB analyse les manifestes, verrous et métadonnées locales JavaScript et Python sous l’identité du projet
- **AND** le modèle générique documente les entrées de ces inventaires
- **AND** CAB génère uniquement le modèle courant enrichi par ses collecteurs

#### Scenario: Détecter une modification locale ou externe de DEVOPS.md

- **WHEN** un éditeur ou un outil externe, tel que DIU, modifie le DEVOPS.md d’un projet
- **THEN** CAB compare l’empreinte sur disque à la dernière empreinte qu’il a écrite et stockée dans la table PostgreSQL des projets
- **AND** CAB régénère le relevé sur l’événement avec contrôle de concurrence et remplacement atomique en cas de succès
- **AND** CAB enregistre l’empreinte du résultat, la diffuse via Electric et évite une nouvelle régénération sur son propre événement

#### Scenario: Comparer la référence sans écraser un relevé

- **WHEN** la fiche du projet est consultée pendant la réconciliation
- **THEN** CAB expose son empreinte et la référence générique effectivement utilisée
- **AND** la consultation conserve le fichier courant jusqu’à un remplacement vérifié

#### Scenario: Restaurer la hiérarchie d’un relevé existant

- **WHEN** CAB crée un relevé ou réconcilie un relevé historique ou en mode inventory
- **THEN** le relevé reprend la hiérarchie complète du modèle générique et insère les inventaires JavaScript et Python sous leurs rubriques parentes
- **AND** CAB remplace aussi les relevés qui contiennent Notes locales, même si les empreintes antérieures étaient cohérentes
- **AND** une modification concurrente ou un échec du générateur laisse le fichier courant en place
- **AND** une réconciliation suivante évite une nouvelle écriture si le document et son empreinte sont déjà à jour

#### Scenario: Insérer les observations de compilation Python

- **WHEN** le collecteur de compilation retourne son titre historique et les observations d’outils
- **THEN** CAB insère les observations dans Langages → Python → Outils de compilation et conserve ce titre de rubrique unique
- **AND** CAB reprend un bloc existant affecté même si son modèle de référence est inchangé
- **AND** CAB publie l’empreinte du résultat sous la même règle de génération neuve

#### Scenario: Régénérer manuellement depuis le modèle courant

- **WHEN** un administrateur demande la régénération avec l’empreinte actuelle
- **THEN** CAB construit et publie un document neuf avec le même générateur que la reprise automatique
- **AND** CAB rejette une demande fondée sur une empreinte dépassée

#### Scenario: Spécialiser les sections PostgreSQL pour le projet

- **WHEN** CAB reconstruit un DEVOPS.md de projet
- **THEN** il reprend la section PostgreSQL Client et le rendu des serveurs Devops seulement si la liste PROJECT_DB contient PostgreSQL
- **AND** il conserve la provenance des variables du projet dans la section PostgreSQL Serveur
- **AND** il retire les sections PostgreSQL Client et PostgreSQL Serveur quand PostgreSQL est absent de PROJECT_DB

### Requirement: Paramètres DevOps des bancs et des bases de test

CAB MUST proposer aux administrateurs les paramètres LXC de test dans Administration → DevOps et les déclarations de bases dans DevOps → Base de données. CAB MUST protéger les secrets et effectuer les mises à jour de project.env sous l’identité du projet.

#### Scenario: Appliquer les valeurs configurées

- **WHEN** un projet est créé, rattaché ou réconcilié
- **THEN** CAB ajoute les paramètres LXC configurés et manquants
- **AND** CAB ajoute les variables de chaque base déclarée Devops uniquement si PROJECT_DB contient PostgreSQL
- **AND** les noms suivent les familles PG_HOST, PG_PORT, PG_DATABASE, PG_USERNAME et PG_PASSWORD avec le suffixe `_<INSTANCE>_<BASE>` en majuscules compatible avec une affectation
- **AND** CAB crée l’en-tête `# PostgreSQL de tests` à la suite d’une ligne vide avant les nouvelles variables ou réutilise cet en-tête quand il existe
- **AND** CAB regroupe les variables de cette destination sous cet en-tête, y compris les clés déjà présentes ailleurs dans le fichier
- **AND** CAB conserve les anciennes clés génériques et les autres affectations, même si elles identifient une destination différente

#### Scenario: Renseigner les accès à une base déclarée Devops

- **WHEN** CAB possède un identifiant et un mot de passe enregistrés pour l’OID et le nom de la base déclarée Devops
- **THEN** CAB renseigne les champs d’authentification manquants ou vides de cette destination dans le project.env privé du projet
- **AND** CAB conserve les valeurs non vides et empêche la copie d’un accès vers un hôte, un port, une base ou un utilisateur différent
- **AND** si aucun accès n’est enregistré, les champs d’authentification manquants de la destination restent vides

#### Scenario: Décrire les provenances

- **WHEN** un modèle ou un relevé de projet décrit un banc ou une connexion
- **THEN** CAB affiche la provenance et les noms de variables applicables et garde les valeurs d’authentification hors du document et des projections publiques

### Requirement: Catalogue vivant des modèles locaux d’un projet

CAB MUST proposer Modèles à l’adresse `/projects/<PROJECT>/templates` et y présenter les fichiers correspondant au catalogue générique qui existent à la racine du projet. La table PostgreSQL des projets MUST stocker leurs SHA-256 et une projection Electric filtrée MUST diffuser les métadonnées à leurs seuls lecteurs autorisés.

#### Scenario: Consulter et suivre un fichier local

- **WHEN** un lecteur du projet ouvre Modèles et qu’un fichier correspondant est créé, modifié, remplacé ou supprimé
- **THEN** la ligne est ajoutée, mise à jour ou retirée sans rechargement et son empreinte porte sur les octets du projet
- **AND** un fichier quasi vide reste ouvrable et les licences restent exclues
- **AND** Electric transmet uniquement les métadonnées du projet autorisé

#### Scenario: Ouvrir une fiche de modèle du projet

- **WHEN** le lecteur clique sur le nom d’un modèle du projet
- **THEN** CAB ouvre une fiche dédiée dans la zone principale avec le parcours d’ouverture du catalogue générique et un moyen de revenir au tableau
- **AND** la navigation des sections conserve les niveaux de titres Markdown y compris sous les manifestes JavaScript
- **AND** le menu du projet propose l’accès Modèles et l’ancienne route DEVOPS renvoie à la fiche DEVOPS du projet

#### Scenario: Ouvrir les documents volumineux du projet

- **WHEN** un projet possède DEVELOPMENT_MAP.md ou TECHNICAL.md sous forme d’un fichier régulier UTF-8 d’au plus 2 Mio
- **THEN** CAB l’inclut dans le catalogue et ouvre le contenu intégral sous la même limite
- **AND** CAB conserve les contrôles d’accès et la protection contre les liens

### Requirement: Provisionnement et synchronisation des documents d’un projet

CAB MUST créer BUILD.md, PROJECT.md, TECHNICAL.md, README.md et DEVELOPMENT_MAP.md depuis les squelettes génériques lorsqu’ils manquent. CAB MUST dériver CODING_RULES.md à partir du modèle effectif. CAB MUST gérer séparément la synchronisation d’AGENTS.md et de .gitignore pour chaque projet. La position 1 s’applique en l’absence de préférence enregistrée.

#### Scenario: Créer ou réconcilier un projet

- **WHEN** CAB crée ou réconcilie un projet admissible
- **THEN** CAB crée de façon exclusive les seuls squelettes manquants
- **AND** CAB compare AGENTS.md au modèle rendu avec l’identité du projet et le réactualise en cas de divergence si sa synchronisation est à 1
- **AND** CAB compare et synchronise .gitignore avec les octets du modèle générique si sa synchronisation est à 1
- **AND** CAB exclut les fichiers dont la synchronisation est à 0 du provisionnement et de la réconciliation automatique
- **AND** une cartographie DEVELOPMENT_MAP.md existante reste la source de vérité
- **AND** CAB conserve les sections de CODING_RULES.md dont les variables de publication correspondent à PROJECT_LANGUAGES
- **AND** CAB conserve uniquement le socle introductif de CODING_RULES.md en l’absence de correspondance

#### Scenario: Modifier la source administrative

- **WHEN** AGENTS.md, .gitignore, CODING_RULES.md ou ses variables de publication changent dans le catalogue générique
- **THEN** CAB recalcule les documents dérivés des projets concernés, en excluant les fichiers dont la synchronisation est à 0
- **AND** la réconciliation automatique préserve une révision locale divergente avant remplacement

#### Scenario: Personnaliser un modèle depuis un projet

- **WHEN** un administrateur ouvre la fiche AGENTS.md ou .gitignore d’un projet
- **THEN** CAB affiche l’interrupteur « Synchronisation avec le Modèle générales » à droite de la ligne du bouton d’ouverture
- **AND** en position 1, « Enregistrer le Modèle » est visible et désactivé
- **AND** en position 0, l’administrateur peut modifier et enregistrer les sections ou le document intégral
- **AND** CAB refuse toute écriture avec une empreinte locale périmée ou sur un chemin réservé par Git
- **AND** CAB conserve le choix en PostgreSQL et diffuse son changement via le catalogue Electric filtré par projet

#### Scenario: Réactiver la synchronisation

- **WHEN** un administrateur passe de 0 à 1
- **THEN** CAB compare le SHA-256 du fichier au SHA-256 du modèle général effectif, rendu pour AGENTS.md et brut pour .gitignore
- **AND** si les empreintes divergent, CAB demande confirmation dans un overview indiquant la perte définitive des modifications propres au projet
- **AND** une annulation conserve le fichier et la position 0
- **AND** CAB refuse une confirmation dès que le fichier ou le modèle a changé
- **AND** après confirmation valide, CAB remplace le fichier sans créer de sauvegarde de la personnalisation et enregistre la position 1
- **AND** si les empreintes concordent, CAB enregistre la position 1 sans remplacement ni confirmation

### Requirement: Séparer les migrations PostgreSQL de l’inscription dans Electric

CAB MUST appliquer le schéma avec `cab` avant la réconciliation de la publication Electric par l’installateur. Une reprise MUST conserver les données et pouvoir inscrire une projection dont la migration est déjà appliquée.

#### Scenario: Mettre à niveau une installation avec des rôles distincts

- **WHEN** l’installation historique à rôles distincts a été convertie et la migration a créé la projection
- **THEN** l’installateur inscrit la projection après validation du schéma
- **AND** répéter l’inscription retrouve la même table sans recréer la publication ni supprimer les données

### Requirement: Maintenance POSIX des racines administrées

CAB MUST appliquer le compte, le groupe et le mode de la politique POSIX enregistrée aux dossiers et fichiers ordinaires des deux racines explicitement définies. Les valeurs de repli et les anciennes configurations sans politique persistée MUST NOT déclencher la maintenance. Les autorisations des ressources privées CAB hors de ces racines suivent leurs protections propres.

#### Scenario: Attributs au fil des événements et réconciliation quotidienne

- **WHEN** la politique est enregistrée puis qu’une entrée est créée, déplacée ou change d’attributs
- **THEN** CAB MUST appliquer les attributs voulus en temps réel et MUST effectuer une réconciliation récursive quotidienne.
- **AND** si les racines sont identiques ou imbriquées, CAB MUST effectuer un seul passage depuis la racine englobante.
- **AND** CAB MUST exclure les liens symboliques, les liens physiques multiples, les points de montage imbriqués, les métadonnées Git et les ressources privées protégées.

#### Scenario: Classement des fichiers

- **WHEN** CAB applique la politique à un fichier ordinaire
- **THEN** un suffixe configuré MUST imposer `0770`.
- **AND** sinon CAB MUST sélectionner le mode à partir de l’entrée de l’index Git du worktree pour un fichier suivi, et du bit d’exécution observé pour les autres.
- **AND** CAB MUST réévaluer les fichiers concernés par un changement d’index, différer le mode si l’index est indisponible ou en conflit et reprendre après une observation valide.

#### Scenario: Politique absente ou désactivée sur une ancienne installation

- **WHEN** CAB charge une installation dont les nouveaux réglages sont encore absents du JSON
- **THEN** les défauts MUST être affichés et CAB MUST attendre l’enregistrement de la politique avant toute opération de maintenance.

#### Scenario: Réactualisation à la demande

- **WHEN** un administrateur choisit « Réactualiser les droits POSIX » à côté d’« Enregistrer »
- **THEN** CAB MUST demander l’exécution immédiate d’une passe avec la politique déjà enregistrée et afficher son état et son résultat.
- **AND** CAB MUST rattacher une demande simultanée à la passe déjà en attente ou en cours.
- **AND** CAB MUST refuser l’exécution si la politique n’est pas enregistrée ou si le demandeur n’est pas administrateur.

#### Scenario: Heure de la passe automatique

- **WHEN** une nouvelle journée UTC commence avec une politique enregistrée
- **THEN** CAB MUST tirer et conserver un créneau aléatoire de cette journée, et lancer la passe au premier contrôle à compter de ce créneau.
- **AND** CAB MUST conserver le créneau et la preuve de passage après redémarrage.
- **AND** une passe manuelle terminée avant le créneau automatique MUST préserver la passe quotidienne. Une même passe MUST pouvoir satisfaire les deux demandes lorsque le créneau est déjà atteint.

### Requirement: Clôture bloquée dans un worktree privé

CAB MUST résoudre le bilan de blocage et le rapport statistique du change à partir du worktree privé vérifié du RUN lorsque ce worktree reste sa source d’écriture. Les protections de chemin MUST s’appliquer aux chemins relatifs à cette racine et les réservations MUST rester rattachées au projet.

#### Scenario: Fermer un RUN qui possède un worktree privé

- **WHEN** la clôture bloquée est autorisée après réconciliation des effets et restitution des ressources du RUN
- **THEN** CAB produit BLOCKERS.md et STATISTICS.md dans le seul change actif du worktree propriétaire
- **AND** CAB atteste l’identité de cette racine ainsi que les chemins relatifs et empreintes des deux rapports avant de déclarer le RUN BLOCKED
- **AND** CAB préserve le dépôt canonique et les autres worktrees

#### Scenario: Vérifier un reçu de blocage

- **WHEN** le même responsable relit le reçu de clôture avec le même identifiant et la même intention
- **THEN** CAB renvoie le reçu d’origine
- **AND** une intention divergente ou une écriture encore incertaine ne déclenche aucun nouveau rapport

#### Scenario: Archiver un RUN dont le blocage est attesté

- **WHEN** le propriétaire ou une autorité CAB demande explicitement l’archivage d’un RUN BLOCKED
- **THEN** CAB MUST vérifier le reçu terminal, ses rapports et leurs empreintes, ainsi que l’absence de bail, d’index ouvert ou d’effet indéterminé
- **AND** CAB MUST archiver sa session en conservant le statut BLOCKED, la progression, les reçus, les index et les sources du RUN
- **AND** CAB MUST refuser un aperçu périmé et retrouver le reçu lors d’une demande identique.

### Requirement: Édition des squelettes locaux depuis le catalogue du projet

Les administrateurs MUST pouvoir éditer BUILD.md, PROJECT.md, TECHNICAL.md et README.md depuis les fiches de Modèles du projet avec l’éditeur du catalogue général. L’édition MUST rester locale au projet.

#### Scenario: Modifier un document local

- **WHEN** un administrateur ouvre une des quatre fiches existantes dans un projet autorisé
- **THEN** l’éditeur permet de modifier les sections et le document complet, et d’enregistrer le modèle
- **AND** CAB inscrit PROJECT_VERSION lorsqu’il est disponible et actualise l’empreinte et les compteurs dans le catalogue et sa projection Electric
- **AND** le modèle général et les fichiers des autres projets restent inchangés

#### Scenario: Protéger la révision et les droits

- **WHEN** une écriture est demandée avec une empreinte périmée, sur un chemin réservé par Git, ou par un compte sans droits d’administration
- **THEN** CAB refuse l’écriture et conserve le fichier courant
- **AND** un conflit de révision conserve le brouillon dans l’éditeur

#### Scenario: Enregistrer une fiche technique volumineuse

- **WHEN** la fiche TECHNICAL.md est enregistrée avec une révision courante et un contenu UTF-8 d’au plus 2 Mio après inscription de la version
- **THEN** CAB applique la même limite lors de l’enregistrement, de la consultation et de l’actualisation du catalogue

### Requirement: Accès direct aux fiches de modèles d’un projet

CAB MUST servir le point d’entrée de l’interface pour les URL de fiches de modèles d’un projet. L’accès aux données MUST suivre l’autorisation du projet.

#### Scenario: Ouvrir ou recharger une fiche projet

- **WHEN** le navigateur demande directement une URL de fiche dans Projets → Modèles
- **THEN** CAB sert l’interface et le routeur ouvre la fiche correspondante
- **AND** les droits du projet et de la fiche déterminent les opérations disponibles

### Requirement: Reconnaissance native d’un report TED publié

Lorsqu’un contrat exige le producteur natif ted-host, CAB MUST reconnaître le report attesté d’un RUN publié à partir de ses propres événements et de son commit publié.

#### Scenario: Clôturer un RUN dont le report TED est déjà acquis

- **WHEN** les événements du contrôle actif, de la revue et du report concordent avec la révision TED, qu’un test sur cette révision a réussi avant le report et que les octets reportés concordent avec le commit du reçu de publication
- **THEN** CAB enregistre une preuve immuable rattachée à ce même RUN et à cette publication
- **AND** la clôture réutilise la preuve sans réémettre le report ni la publication

#### Scenario: Refuser une preuve TED divergente

- **WHEN** un événement, une empreinte, une étape de test ou un fichier du commit ne concorde pas
- **THEN** CAB conserve le motif de preuve manquante et ne déduit aucune nouvelle réussite

#### Scenario: Corriger un contrat Git seul après un report TED

- **WHEN** avant tout effet Git, l’administrateur système confirme la révision du contrat d’un RUN direct Git seul dont le nettoyage est validé, et dont l’exigence de disponibilité concerne le report TED natif
- **THEN** CAB MUST vérifier ses événements ordonnés, un reçu de test sur la révision reportée, les empreintes des sources qualifiées, l’archive et l’absence d’effet actif ou indéterminé
- **AND** CAB MUST reclasser la seule exigence concernée comme vérification ted-host en conservant ses critères, les reçus observés, le RUN et la politique de version
- **AND** la publication suit son passage normal et le report TED est reconnu sur le commit livré, sans rejouer le déploiement
- **AND** une demande identique retrouve son reçu, tandis qu’une révision ou une preuve divergente interdit la correction

#### Scenario: Requalifier les sources Git dont la base a avancé après report

- **WHEN** un RUN de publication Git seule a un report TED natif attesté et un rapprochement d’index CAB vers sa base courante
- **THEN** CAB MUST exécuter les seuls contrôles locaux prévus au contrat dans l’atelier Git en lecture seule malgré un écart de version avec l’hôte
- **AND** CAB MUST vérifier la provenance du report avant d’admettre les contrôles et conserver les résultats du contrôle Git et du report avec leurs révisions respectives
- **AND** une opération d’écriture ou de déploiement reste soumise au routage TED normal
- **AND** un contrôle de sources MUST NOT tenir lieu de nouveau contrôle sur le service actif ni remplacer la comparaison de la preuve TED au commit publié

#### Scenario: Publier un fichier fusionné grâce à une preuve Git distincte

- **WHEN** la publication Git seule d’un RUN reporté sous TED porte sur un chemin fusionné explicitement autorisé
- **THEN** CAB MUST retrouver les octets du report dans une chaîne continue de reçus de rapprochement du même RUN, vérifier les octets de l’arbre Git final et les contrôles de sources en lecture seule sur la révision courante
- **AND** CAB MUST enregistrer une preuve Git bornée au chemin, à ses empreintes, au report historique et à la révision des sources
- **AND** la publication et la clôture MUST comparer le blob du commit à l’empreinte Git autorisée et conserver le reçu TED pour le déploiement d’origine
- **AND** une preuve périmée, un chemin non autorisé ou une chaîne divergente MUST être refusé avant effet, tandis qu’une demande identique retrouve son reçu

### Requirement: Inventaire des paquets système
CAB MUST collecter les paquets Debian installés, les applications Flatpak système et lire les paquets Github du catalogue CAB. CAB MUST conserver dans la table PostgreSQL `devops` le dernier relevé réussi par source, sa provenance, sa date et le résultat de la dernière tentative. L’API d’inventaire MUST exiger une authentification et lire la table sans lancer de collecte.

#### Scenario: Relire un relevé après redémarrage
- **WHEN** une collecte réussit et que CAB redémarre
- **THEN** l’API restitue le dernier relevé conservé et sa date

#### Scenario: Source indisponible
- **WHEN** une collecte échoue
- **THEN** le portail indique l’indisponibilité de la source et conserve la dernière collecte réussie de cette catégorie
- **AND** une collecte aboutissant sans logiciel est distinguée d’une source indisponible

### Requirement: Catalogue Github administrable depuis DevOps

CAB MUST conserver les métadonnées de chaque paquet Github en PostgreSQL. Un administrateur MUST pouvoir ajouter un dépôt Github public par nom et URL, puis configurer le canal et l’artefact. CAB MUST inclure par défaut Codex CLI et OpenCode CLI stable en version majeure 2.

#### Scenario: Consulter les paquets

- **WHEN** l’utilisateur ouvre l’onglet Github
- **THEN** CAB MUST afficher Application et Paquet sur deux lignes, Version Locale, Version Github, État, Horodatage sur deux lignes et Actions
- **AND** CAB MUST appliquer la typographie Sessions, trois lignes minimum, dix paquets maximum par page, recherche et navigation

#### Scenario: Exécuter une opération

- **WHEN** l’administrateur confirme Installer, Mettre à jour ou Désinstaller dans l’overview
- **THEN** CAB MUST vérifier l’artefact, exposer les états applicables et garder un reçu
- **AND** Désinstaller MUST être visible uniquement si le paquet est installé et MUST préserver ses données et sa configuration

#### Scenario: État vérifié indépendamment

- **WHEN** une source est indisponible ou un paquet est en retard
- **THEN** CAB MUST rendre le diagnostic ou l’icône d’actualisation avec une infobulle
- **AND** CAB MUST conserver les métadonnées vérifiées et laisser les autres paquets consultables.

### Requirement: Actualisation manuelle d’un paquet Github

CAB MUST permettre à un administrateur de demander l’actualisation des métadonnées d’un paquet depuis la colonne Actions. CAB MUST employer une icône et un libellé accessible distincts de Mettre à jour.

#### Scenario: Vérifier un seul paquet

- **WHEN** un administrateur choisit Actualiser pour un paquet
- **THEN** CAB MUST relire son état local et rechercher sur Github la dernière version disponible compatible avec son canal et son artefact, dès que les opérations de ce paquet le permettent et indépendamment du délai de collecte automatique
- **AND** CAB MUST afficher l’attente et le résultat de la vérification, regrouper les demandes concurrentes du même paquet et conserver les dernières métadonnées valides si une source échoue
- **AND** CAB MUST exécuter l’actualisation sans télécharger ni installer l’artefact

#### Scenario: Ouvrir les détails et le dépôt

- **WHEN** l’utilisateur active le nom d’un logiciel dans le tableau
- **THEN** CAB MUST ouvrir l’overview de son installation
- **AND** le nom de dépôt sous celui du logiciel MUST ouvrir le dépôt Github correspondant

### Requirement: Vue d’ensemble du système DevOps

La page Système MUST présenter l’hôte CAB dans un bloc illustré. La page Paquets MUST présenter les moteurs APT, GitHub et Flatpak dans trois blocs illustrés de même hauteur. Les informations MUST être exposées en lecture seule aux utilisateurs authentifiés. Les blocs MUST suivre la grille, la largeur et la typographie des blocs de la fiche Projet.

#### Scenario: Consulter les caractéristiques de l’hôte

- **WHEN** l’utilisateur ouvre Système à la route `/devops/system`
- **THEN** le seul bloc affiche le logo et le nom du système, puis la distribution, la version, le nom de code, le noyau et l’architecture sur deux colonnes libellé et valeur, avec les mêmes règles typographiques que la fiche Projet
- **AND** le lien Paquets ouvre `/devops/system/packages`

#### Scenario: Consulter les moteurs de paquets

- **WHEN** l’utilisateur ouvre Paquets à la route `/devops/system/packages`
- **THEN** la page affiche les blocs APT avec le logo Debian, GitHub avec son logo et Flatpak avec son logo, dans cet ordre
- **AND** chaque bloc indique ses caractéristiques, le nombre de logiciels installés et la date du relevé existant, avec un accès à son inventaire

#### Scenario: Afficher les données manquantes

- **WHEN** une information manque ou son relevé est indisponible
- **THEN** le bloc affiche un état explicite et conserve le dernier relevé disponible
- **AND** les autres blocs restent consultables et les blocs de Paquets s’empilent à faible largeur

### Requirement: Catalogue autonome des applications Flatpak

CAB MUST conserver un catalogue Flatpak en PostgreSQL et permettre sa consultation authentifiée sur la page Flatpak existante. Le catalogue MUST préconfigurer NotepadNext et Postman depuis le remote système Flathub sur la branche stable. L'inventaire système reste consultable.

#### Scenario: Consulter les applications gérées

- **WHEN** l'utilisateur ouvre la page Flatpak
- **THEN** CAB affiche application, identifiant, versions locale et du dépôt configuré, état, horodatage et actions, avec recherche, pagination et fiche de détail
- **AND** CAB distingue absence, indisponibilité et dernière observation conservée

#### Scenario: Identifier une mise à jour

- **WHEN** une révision du dépôt configuré diffère de la révision installée de la référence gérée
- **THEN** CAB présente la mise à jour même si le libellé de version est identique

### Requirement: Opérations confirmées sur les applications Flatpak

CAB MUST soumettre les installations, mises à jour et désinstallations confirmées par un administrateur au moteur Flatpak système. CAB MUST limiter la commande à la référence configurée, vérifier son état avant et après l'action et conserver un reçu.

#### Scenario: Installer ou désinstaller avec préservation des données

- **WHEN** l'administrateur confirme l'installation ou la désinstallation d'une des applications gérées
- **THEN** CAB vérifie le client Flatpak et la provenance, applique l'opération ciblée si nécessaire, puis relève le résultat
- **AND** CAB préserve les données utilisateur, les remotes et les autres applications

#### Scenario: Demande répétée ou état concurrent

- **WHEN** une demande est répétée ou que l'état a changé depuis la confirmation
- **THEN** CAB réutilise le reçu, constate que l'état souhaité est déjà atteint ou demande une nouvelle confirmation sans rejouer un effet incertain

#### Scenario: Prérequis absent ou lecture en échec

- **WHEN** CAB ne peut pas vérifier l'état requis pour l'opération
- **THEN** CAB conserve les dernières observations réussies, indique le diagnostic et ne lance pas l'opération

### Requirement: Catalogue autonome des paquets APT

CAB MUST présenter un catalogue authentifié de paquets APT gérés, distinct de l'inventaire système. Chaque paquet MUST être rattaché à un dépôt identifié. Le premier paquet est chatgpt, présenté comme Codex, avec un défaut absent lorsque son état local ne permet pas une adoption installée.

#### Scenario: Adopter Codex présent sur l'hôte

- **WHEN** dpkg détecte chatgpt installé au premier relevé
- **THEN** CAB affiche son état installé et la source APT OpenAI détectée

#### Scenario: Ajouter un paquet au catalogue

- **WHEN** un administrateur ouvre le catalogue APT
- **THEN** CAB affiche **Ajouter un paquet APT** immédiatement à gauche d’**Actualiser** dans la barre du catalogue
- **AND** le tableau n’est suivi d’aucun formulaire ou bouton de vérification pour l’ajout
- **WHEN** l’administrateur active **Ajouter un paquet APT**
- **THEN** CAB ouvre un Overview avec le nom de l’application, le nom exact du paquet APT et la liste facultative des paquets APT liés séparés par des virgules
- **AND** l’Overview rassemble la vérification dans les index actifs, le choix du dépôt en cas d’ambiguïté et la confirmation de l’ajout
- **AND** une fois l’ajout confirmé, CAB enregistre la provenance et affiche les liens dans la fiche de l’application

#### Scenario: Consulter le catalogue sans droit d’administration

- **WHEN** un utilisateur authentifié sans droit d’administration consulte le catalogue APT
- **THEN** CAB masque l’action **Ajouter un paquet APT**

### Requirement: Opérations confirmées des paquets APT

CAB MUST vérifier et enregistrer le plan confirmé par l'administrateur puis observer l'état réel après l'opération. CAB MUST inclure les recommandations lors d'une installation ciblée et mémoriser les paquets liés qu'il a effectivement installés.

#### Scenario: Désinstaller une application avec des paquets liés

- **WHEN** un administrateur prépare la désinstallation du paquet principal
- **THEN** CAB propose uniquement les liens absents avant leur installation par CAB et qui ne sont plus requis ailleurs
- **AND** CAB montre les liens conservés avec leur motif et refuse tout retrait supplémentaire hors plan confirmé
- **AND** CAB conserve les données de configuration des paquets

#### Scenario: Conserver un lien partagé

- **WHEN** un paquet lié était déjà présent ou reste nécessaire à un paquet installé ou à une autre application CAB
- **THEN** CAB conserve le paquet lié et explique la décision

#### Scenario: Plan APT concurrent

- **WHEN** le plan change après confirmation
- **THEN** CAB demande une nouvelle confirmation avant mutation

#### Scenario: Réconcilier un reçu de paquets interrompu

- **WHEN** une mutation de paquets APT demeure indéterminée après sa soumission
- **THEN** CAB MUST comparer l’état dpkg stable à toutes les postconditions du plan enregistré avant la mutation, y compris les versions des dépendances et recommandations prévues
- **AND** CAB MUST conserver le même reçu et lever sa protection uniquement si toutes les postconditions sont observées, sans exécuter de nouveau le plan
- **AND** CAB MUST éviter d’attribuer à son installation les liens dont la provenance de l’effet ne peut pas être établie

#### Scenario: Conserver une protection APT en l’absence de preuve

- **WHEN** l’état attendu est absent du reçu, le relevé est indisponible, une mutation est encore en cours ou une postcondition manque
- **THEN** CAB MUST conserver l’état indéterminé et la protection du catalogue

### Requirement: Administration des dépôts APT

CAB MUST inventorier les sources actives de l'hôte et les définitions DIU, puis présenter leur URL, leur clé, sa validité connue et la date du dernier relevé. CAB MUST exposer aux administrateurs les actions Actualiser, Éditer, Activer et Désactiver et préserver le lien entre un paquet CAB installé et sa source.

#### Scenario: Créer une source signée

- **WHEN** un administrateur confirme l'URL du dépôt, l'URL de sa clé et les paramètres de la source
- **THEN** CAB vérifie le trousseau dédié et l'index signé avant activation
- **AND** CAB conserve la configuration précédente si la validation échoue

#### Scenario: Parcourir les paquets d'un dépôt

- **WHEN** l'utilisateur ouvre la fiche d'un dépôt
- **THEN** CAB présente les paquets de ses index avec recherche et dix lignes par page

#### Scenario: Dépôt nécessaire à une installation CAB

- **WHEN** une désactivation est demandée pour la source d'un paquet CAB installé
- **THEN** CAB protège la source et affiche le paquet concerné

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

### Requirement: Reprendre une étape après restitution locale du navigateur

CAB MUST exposer une reprise de la restitution locale sur preuve et sans demander un nouvel essai. CAB MUST conserver l’historique des opérations et l’identité du RUN.

#### Scenario: Reprendre le passage existant

- **WHEN** la restitution du navigateur a été vérifiée et enregistrée
- **THEN** CAB permet au codeur de reprendre le passage du même RUN suivant ses contrôles ordinaires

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

### Requirement: Dépôts APT adaptés à la Debian de l’hôte

CAB MUST sélectionner les définitions de dépôts Debian, MongoDB Community, Proxmox VE, Tailscale, Debian Multimedia, PostgreSQL PGDG, Microsoft Packages, GitLab CE et EE, GitLab Runner et MariaDB Community d’après le nom de code de l’hôte Debian. Les profils initiaux sont Debian 13 Trixie et Debian 14 Forky. Les suites proposées MUST correspondre à une publication attestée du fournisseur pour la version et le dépôt concernés.

#### Scenario: Consulter les dépôts sur Debian 13 Trixie

- **WHEN** CAB tourne sur Debian 13 Trixie
- **THEN** le tableau présente les quatre suites Debian Trixie, Proxmox VE, Tailscale, Debian Multimedia, PostgreSQL PGDG, Microsoft Packages, GitLab CE, GitLab EE, GitLab Runner et MariaDB Community 11.8 pour Trixie
- **AND** MongoDB Community 9.0 est proposé sur amd64, architecture dont l’index publie le serveur
- **AND** les suites des autres versions Debian des familles concernées et Webmin Sarge sont masqués

#### Scenario: Consulter les dépôts sur Debian 14 Forky

- **WHEN** CAB tourne sur Debian 14 Forky
- **THEN** le tableau présente les quatre suites Debian Forky, Tailscale, Debian Multimedia, PostgreSQL PGDG et GitLab Runner pour Forky
- **AND** aucun préréglage MongoDB Community, Proxmox VE, Microsoft Packages, GitLab CE, GitLab EE ou MariaDB Community 11.8 sur Forky n’est proposé avant qu’une publication adaptée soit attestée
- **AND** les anciennes entrées Trixie ou Bookworm des familles concernées sont masquées même si elles figurent dans les sources locales ou un relevé persistant

#### Scenario: Préserver les sources et opérations APT

- **WHEN** la sélection visible est calculée ou recalculée
- **THEN** CAB conserve les fichiers APT, les identifiants des sources locales et les références de provenance des paquets gérés
- **AND** les autres familles de dépôts restent visibles selon leur relevé
- **AND** une activation suit le parcours existant avec trousseau dédié et index signé

#### Scenario: Consulter les dépôts complémentaires indépendants du nom de code Debian

- **WHEN** CAB affiche le catalogue des dépôts
- **THEN** Kubernetes 1.38 est proposé sur sa suite plate et Caddy sur sa suite any-version et Claude Code sur le canal officiel stable
- **AND** ces entrées sont présentées sur Trixie et Forky

#### Scenario: Consulter les branches NodeSource maintenues

- **WHEN** CAB tourne sur Debian 13 Trixie ou une version supérieure sur amd64 ou arm64
- **THEN** le catalogue propose les branches NodeSource maintenues 22.x, 24.x et 26.x via nodistro
- **AND** CAB reprend l’identifiant d’une source locale correspondant déjà à la branche proposée
- **AND** les branches non maintenues et les préversions ne sont pas proposées comme définitions par défaut

### Requirement: Gestion des serveurs PostgreSQL dans DevOps

Sur Debian 13, CAB MUST gérer uniquement les serveurs PostgreSQL 16, 17, 18 et 19 dans son catalogue et afficher les majeures par ordre croissant. Le catalogue MUST regrouper les actions APT par majeure et la page Instances MUST identifier chaque cluster installé.

#### Scenario: Consulter les informations d’un bloc

- **WHEN** l’utilisateur consulte un bloc PostgreSQL
- **THEN** CAB présente sa source, le paquet APT, le binaire, la version complète, la licence et la ligne Instance(s) dans cet ordre. Instance(s) MUST afficher uniquement le nom cliquable du cluster. Les blocs MUST NOT afficher de lignes Serveur et Port
- **AND** le nom cliquable reprend la typographie et la couleur du lien Licence dans le même bloc
- **AND** APT ouvre le catalogue du moteur, la source ouvre son Overview et la licence ouvre la fiche PostgreSQL de CAB
- **AND** le bloc présente une colonne de libellés et une colonne de valeurs rapprochée. Le chemin du binaire reste sur une ligne

#### Scenario: Retirer une majeure du catalogue

- **WHEN** une majeure cesse d’être gérée dans le catalogue
- **THEN** CAB conserve les paquets locaux, données et reçus existants

#### Scenario: Consulter PostgreSQL 17

- **WHEN** Debian et PGDG fournissent PostgreSQL 17
- **THEN** les deux entrées du catalogue APT désignent leurs dépôts respectifs et chacune lie le paquet qui fournit le client psql versionné
- **AND** l’éditeur expose les sources disponibles et reflète la provenance observée, avec un état explicite si celle-ci est indéterminée

#### Scenario: Confirmer une installation

- **WHEN** un administrateur confirme l’ajout d’un cluster nommé
- **THEN** CAB MUST activer son dépôt si nécessaire, actualiser les index signés et installer via le moteur le paquet serveur, ses recommandations APT et ses paquets liés dans le catalogue
- **AND** CAB MUST vérifier le plan APT et demander une nouvelle confirmation si un plan déjà confirmé a changé
- **AND** CAB MUST créer et démarrer le cluster demandé et vérifier son identité et ses paramètres effectifs

#### Scenario: Changer la source de PostgreSQL 17

- **WHEN** un administrateur choisit l’autre source pour PostgreSQL 17 installé
- **THEN** CAB présente le plan comparant versions, provenance, paquets liés et clusters affectés
- **AND** après confirmation CAB effectue le remplacement admissible en conservant les chemins des clusters et vérifie leur remise en service et la provenance
- **AND** un retour de version requiert une confirmation dédiée et un plan compatible
- **AND** un même reçu ne déclenche pas une nouvelle mutation ni un redémarrage supplémentaire

#### Scenario: Actualiser les mises à jour PostgreSQL

- **WHEN** un administrateur actualise un bloc installé
- **THEN** CAB vérifie les candidats du dépôt suivi pour le serveur et ses paquets liés
- **AND** lorsque le plan contient une mise à jour, CAB accentue le bloc et propose un Overview depuis la bulle Mise à jour

#### Scenario: Protéger la présence du serveur PostgreSQL de CAB

- **GIVEN** une instance locale dessert le serveur et le port PostgreSQL configurés dans Administration / Base de données
- **WHEN** l’inventaire et le catalogue des paquets sont consultés
- **THEN** l’interrupteur de l’instance protège le service et ouvre un Overview indiquant que ce cluster héberge la base applicative CAB. Le catalogue ne propose pas de désinstaller le paquet serveur de sa majeure
- **AND** CAB MUST refuser le retrait de ce paquet avant tout effet, y compris depuis une autre entrée APT de la même majeure
- **AND** CAB MUST refuser l’arrêt de l’instance protégée et tout changement de source du paquet de sa majeure avant effet, y compris depuis un autre cluster de cette majeure
- **AND** le retrait d’une majeure indépendante reste soumis aux contrôles ordinaires

#### Scenario: Retirer le paquet serveur

- **WHEN** un administrateur confirme le retrait d’une version PostgreSQL admissible
- **THEN** CAB protège les clusters utilisés par CAB, exclut la purge et le retrait automatique et conserve les données et la configuration
- **AND** CAB conserve les informations observables sur les données du cluster après le retrait

#### Scenario: Consulter la documentation officielle

- **WHEN** l’utilisateur active le logo d’un bloc PostgreSQL
- **THEN** le lien MUST ouvrir la documentation officielle de la majeure du bloc
- **AND** CAB affiche le titre en surbrillance lorsque le paquet serveur est installé localement

#### Scenario: Éditer une variante dans le tableau APT

- **WHEN** un administrateur édite une ligne PostgreSQL
- **THEN** CAB MUST identifier la variante par sa clé de catalogue et permettre l’édition du libellé et des paquets liés additionnels
- **AND** le champ Paquets liés additionnels MUST être prérempli avec psql suivi des autres liens enregistrés
- **AND** CAB conserve le nom du paquet serveur, son dépôt et le lien obligatoire vers son paquet client versionné en traduisant l’alias psql
- **AND** l’enregistrement vérifie les révisions et laisse les opérations de paquets indépendantes

#### Scenario: Actualiser depuis une ligne PostgreSQL

- **WHEN** un administrateur actualise une variante dans le tableau APT
- **THEN** CAB MUST permettre le relevé que le paquet soit installé ou absent
- **AND** CAB actualise les index actifs et vérifie les versions des paquets liés
- **AND** CAB indique le dépôt inactif et réserve son activation à une confirmation distincte

### Requirement: Classement des tableaux de paquets DevOps

CAB MUST classer les tableaux des trois moteurs sur la colonne Application / Paquet.

#### Scenario: Classer les applications avant pagination

- **WHEN** l’utilisateur consulte les paquets APT, Github ou Flatpak
- **THEN** CAB MUST classer les résultats par nom d’application puis par nom ou identifiant du paquet affiché, avant pagination

### Requirement: Cycle de vie du moteur Flatpak système

CAB MUST afficher le même 0/1 à droite du titre du bloc Flatpak et après Mettre à jour dans le catalogue, selon l’état réellement observé sur l’hôte. Seul un administrateur MUST pouvoir confirmer un changement dans un Overview présentant les effets APT et Flatpak. CAB MUST distinguer l’absence, la configuration incomplète et l’observation indisponible. CAB MUST limiter les catalogues à la consultation si le moteur est indisponible, y compris via API, et conserver les derniers relevés.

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

#### Scenario: Consulter et utiliser la bascule depuis le catalogue

- **WHEN** un administrateur ouvre le catalogue Flatpak à 390 ou 1440 pixels
- **THEN** l’ordre des actions est Actualiser, Mettre à jour et interrupteur 0/1 tout à droite
- **AND** l’interrupteur ouvre le même Overview que le bloc Flatpak de la page Paquets
- **AND** le dernier état observé reste affiché pendant la confirmation et la bascule suit le nouveau relevé de l’hôte

#### Scenario: Réactiver le moteur depuis le catalogue en lecture seule

- **WHEN** Flatpak est absent et un administrateur consulte son catalogue
- **THEN** Actualiser et Mettre à jour sont désactivés
- **AND** l’administrateur peut ouvrir l’Overview d’activation depuis le 0/1

### Requirement: Dépôts Flatpak système

CAB MUST présenter les onglets Paquet et Dépôts sur la page du catalogue Flatpak. Dépôts MUST présenter les remotes système et leur état, dont Flathub officiel par défaut. Un administrateur MUST pouvoir ajouter un dépôt supplémentaire après un Overview présentant sa provenance et sa vérification de signature. CAB MUST préserver un dépôt utilisé par une application installée.

#### Scenario: Ajouter une origine supplémentaire

- **WHEN** un administrateur confirme l’ajout d’un dépôt système vérifié
- **THEN** CAB ajoute le dépôt et permet de l’utiliser comme origine d’une application du catalogue

### Requirement: Compte PostgreSQL unique pour CAB

CAB MUST utiliser `cab` comme unique rôle de connexion PostgreSQL pour son service, les migrations Django, ses sauvegardes et Electric. Ce rôle MUST posséder la base CAB et ses objets applicatifs et de réplication, avec l’attribut `REPLICATION` requis par Electric. L’administration MUST présenter uniquement l’identifiant commun et son mot de passe pour les connexions PostgreSQL de CAB.

#### Scenario: Installation neuve

- **WHEN** l’administrateur initialise CAB
- **THEN** CAB, Django, la sauvegarde logique et Electric utilisent `cab` avec le même mot de passe PostgreSQL
- **AND** les anciens noms de rôles requis pour les migrations historiques ne permettent ni connexion ni réplication

#### Scenario: Mise à niveau d’une installation à rôles distincts

- **WHEN** l’installateur configure le paquet sur une base CAB existante avec ses comptes historiques
- **THEN** il conserve le mot de passe applicatif existant et lui transfère la propriété des objets CAB
- **AND** les anciens comptes CAB perdent la connexion et la réplication
- **AND** les données, le slot valide et le périmètre de la publication sont préservés
- **AND** une reprise converge vers le même état

#### Scenario: Renommer le compte applicatif d’une installation déjà unifiée

- **WHEN** la mise à niveau Debian trouve le rôle `cab_app` propriétaire de la base et aucun rôle `cab`
- **THEN** l’installateur renomme le rôle en `cab` en préservant son identité, ses droits, ses données, sa publication et son slot Electric
- **AND** CAB reprend ses connexions, migrations, sauvegardes et abonnements avec `cab`

#### Scenario: Reprendre une mise à niveau interrompue après le renommage

- **WHEN** PostgreSQL a déjà validé le renommage et la configuration désigne encore `cab_app`
- **THEN** l’installateur vérifie le rôle `cab` et finalise uniquement la configuration

#### Scenario: Refuser une collision de rôles

- **WHEN** un rôle `cab` existe déjà en plus de `cab_app`
- **THEN** l’installateur refuse la conversion et conserve les rôles, leurs objets et le slot

#### Scenario: Fermer une connexion résiduelle avant le renommage

- **WHEN** une connexion à un ancien rôle CAB est encore visible au début du renommage et se ferme dans les trente secondes
- **THEN** l’installateur attend sa fermeture et reprend le renommage dans le paramétrage Debian en cours
- **AND** Electric reprend le slot valide et CAB revient à READY

#### Scenario: Refuser le renommage avec une connexion persistante

- **WHEN** une connexion à un ancien rôle CAB est encore visible à la fin de l’attente de trente secondes
- **THEN** l’installateur refuse le renommage avec le diagnostic `postgres-cab-legacy-account-in-use`
- **AND** la connexion, les rôles, les données, le slot et le reçu initial sont préservés
- **AND** le paramétrage peut reprendre après fermeture de la connexion

### Requirement: Métadonnées des instances PostgreSQL dans DevOps

Le titre Instances MUST reprendre l’espace sous le menu horizontal des pages Projets. Les cartes MUST représenter les clusters installés. Un cluster arrêté MUST rester affiché pour pouvoir être redémarré. CAB MUST stocker en base les réglages et les observations par cluster. Le menu de cette rubrique et de ses fiches MUST proposer Maison vers /devops/database et un lien par cluster en ligne. Les liens MUST ouvrir les fiches par nom et distinguer les homonymes par leur majeure.

#### Scenario: Sélectionner une catégorie d’instances

- **WHEN** l’utilisateur ouvre ou recharge /devops/database
- **THEN** CAB MUST afficher sous le titre Instances les onglets Docker, MariaDB et PostgreSQL dans cet ordre, avec PostgreSQL sélectionné
- **AND** le panneau PostgreSQL MUST présenter les blocs des clusters existants, avec leurs liens et leurs actions
- **WHEN** l’utilisateur sélectionne Docker ou MariaDB à la souris ou au clavier
- **THEN** CAB MUST afficher « Inventaire non disponible » dans le panneau correspondant

#### Scenario: Consulter une instance

- **WHEN** l’utilisateur active un nom de cluster depuis un bloc ou le menu
- **THEN** CAB ouvre la fiche du cluster par une route dédiée, dont /devops/database/cab pour le cluster cab sur l’hôte
- **AND** CAB résout chaque cluster séparément. La route /devops/database/postgresql-17 MUST NOT ouvrir une fiche de cluster

#### Scenario: Installer avec des ports occupés

- **WHEN** un administrateur sélectionne Ajouter une instance de base de donnée
- **THEN** CAB MUST ouvrir un Overview proposant PostgreSQL 16, 17, 18 et 19, le type APT, le paquet déduit de la majeure, ses sources disponibles et le nom du cluster
- **AND** CAB MUST proposer 127.0.0.1 et le premier port disponible sur l’hôte à partir de 5432, par incréments de un
- **AND** le moteur MUST vérifier de nouveau le nom, l’adresse et la disponibilité du port avant l’effet

#### Scenario: Éditer l’adresse et le port

- **WHEN** l’administrateur active Éditer sur un bloc modifiable et confirme des réglages
- **THEN** CAB valide les valeurs, revérifie la disponibilité avant bascule et refuse un port occupé, y compris par Docker
- **AND** CAB vérifie le serveur et le port effectifs avant de confirmer l’application et rétablit les réglages précédents si le redémarrage échoue
#### Scenario: Afficher la commande Éditer sur les blocs d’instances

- **WHEN** un administrateur actionne l’interrupteur 0/1 d’une instance modifiable
- **THEN** CAB MUST démarrer ou arrêter le service systemd du cluster en conservant ses données et ses paquets
- **AND** chaque bloc MUST afficher Éditer. L’éditeur d’un paquet proposé par plusieurs dépôts MUST proposer un sélecteur Source avec les champs Serveur et Port
- **AND** un changement de Source MUST reprendre le parcours APT de changement de provenance. Le sélecteur MUST être grisé pour l’instance protégée et lorsque sa majeure ne peut pas changer de source

#### Scenario: Présenter le cluster utilisé par CAB dans la liste

- **WHEN** un utilisateur active Éditer sur le bloc du cluster utilisé par CAB
- **THEN** CAB MUST ouvrir l’Overview avec les réglages disponibles en lecture seule et Enregistrer grisé
- **AND** l’Overview MUST NOT émettre de demande de modification. Le bloc MUST NOT afficher de libellé de protection

#### Scenario: Consulter le cluster utilisé par CAB

- **WHEN** un utilisateur ouvre la fiche du cluster utilisé par CAB
- **THEN** CAB indique que l’instance est protégée et permet de consulter ses bases
- **AND** l’API MUST refuser toute mutation de ses réglages d’écoute et toute modification d’un rôle existant avant tout effet sur ce cluster. Les actions sur ses bases ordinaires suivent les scénarios d’édition et de suppression. La création d’une base et de son nouveau rôle dédié suit le scénario de création

#### Scenario: Aligner la largeur des cartes d’instances sur les blocs standard

- **WHEN** le panneau PostgreSQL affiche une ou plusieurs instances
- **THEN** les cartes MUST suivre la même grille et les mêmes règles de largeur que les blocs de la fiche Projet, pour une largeur disponible et un nombre de blocs équivalents
- **AND** la grille MUST appliquer les réglages de largeur minimale, d’espacement, de nombre maximal par ligne et d’empilement du profil actif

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

### Requirement: Arbitrage de la bascule des candidats TED concurrents

CAB MUST ordonner les candidats prêts sur une même cible et exiger les réservations exclusives du passage avant une bascule. Ces réservations MUST couvrir le Web et le contrôleur du runtime lorsqu’il est utilisé. CAB MUST protéger l’effet jusqu’au report attesté ou à la restauration vérifiée.

#### Scenario: Deux candidats demandent la même bascule

- **WHEN** plusieurs candidats privés sont prêts pour une cible
- **THEN** CAB MUST admettre une seule bascule à la fois et exposer l’attente des autres
- **AND** CAB MUST vérifier la révision de la cible et les réservations avant l’effet

#### Scenario: L’effet de la bascule est incertain

- **WHEN** CAB ne peut pas confirmer le résultat d’une émission de bascule ou de restauration
- **THEN** CAB MUST conserver la protection de la cible et réconcilier la même opération avant d’admettre une autre bascule

#### Scenario: Requalifier un candidat sur une nouvelle base

- **WHEN** la base a évolué avant la bascule d’un candidat privé
- **THEN** CAB MUST continuer de vérifier les modules de production installés et les fichiers cadrés, indépendamment des différences de modules de test non cadrés
- **AND** CAB MUST réconcilier une modification de préimage seulement si les trois copies ont été vérifiées et que leur fusion est sans conflit
- **AND** CAB MUST préserver le candidat en cas d’écart ou de conflit et réutiliser le même RUN
- **AND** CAB MUST conserver les preuves du candidat précédent et demander une nouvelle qualification du candidat rapproché avant bascule

#### Scenario: Clôturer une sonde au refus d’exclusivité attendu

- **GIVEN** un RUN direct cadré pour vérifier le refus de prévol TED exclusif se termine à l’étape de prévol avec le refus attendu attesté
- **WHEN** son propriétaire natif demande explicitement une clôture sur preuve
- **THEN** CAB MUST vérifier le reçu d’origine, l’identité du RUN et l’absence de change source, de réservation et d’effet métier
- **AND** CAB MUST enregistrer un reçu terminal typé sur le même RUN, préserver l’événement de prévol et laisser la sonde sans rejeu
- **AND** CAB MUST retourner le même reçu à demande identique et refuser un motif différent, une preuve périmée ou un effet non réconcilié

### Requirement: Protection de la clôture d’une recette TED privée

CAB MUST contrôler que le profil de recette privée ne peut ni publier, ni agir sur le déploiement actif, y compris après une tentative de changement de mandat. La décision d’archivage MUST vérifier le sceau de recette et l’empreinte du rapport du RUN.

#### Scenario: Une autre session utilise le portail

- **GIVEN** un autre RUN réserve le déploiement actif
- **WHEN** la recette privée a qualifié ses contrôles et restitue son atelier
- **THEN** CAB MUST permettre la clôture et l’archivage de cette recette sur ses preuves propres

#### Scenario: Une ressource ou un effet demeure protégé

- **WHEN** une opération de la recette reste incertaine ou l’atelier ne peut être rendu de façon vérifiable
- **THEN** CAB MUST conserver ses protections et refuser la clôture réussie

### Requirement: Commandes d’ajout des onglets APT

Dans l’onglet Dépôts, CAB MUST afficher pour les administrateurs le bouton « Ajouter un dépôt » immédiatement à gauche d’« Actualiser » dans l’en-tête. Le bouton MUST être désactivé si le catalogue APT est occupé et MUST ouvrir le parcours existant de création d’une source signée. Le formulaire d’ajout de paquet APT MUST apparaître uniquement dans l’onglet Paquets, pour les administrateurs.

#### Scenario: Ouvrir la création d’un dépôt APT

- **WHEN** un administrateur sélectionne l’onglet Dépôts avec le catalogue disponible puis active « Ajouter un dépôt »
- **THEN** CAB ouvre le dialogue de création de dépôt depuis l’en-tête
- **AND** le panneau Dépôts ne présente ni bouton « + » d’ajout ni formulaire d’ajout de paquet

#### Scenario: Inscrire un paquet APT

- **WHEN** un administrateur sélectionne l’onglet Paquets
- **THEN** CAB présente le formulaire avec le nom de l’application, le nom exact du paquet APT et les paquets liés
- **AND** l’en-tête ne présente pas le bouton « Ajouter un dépôt »

#### Scenario: Consulter APT en lecture seule

- **WHEN** un utilisateur sans droits d’administration ouvre les onglets APT
- **THEN** CAB masque les commandes d’ajout de dépôt et de paquet

### Requirement: Inventaire initial des outils de conteneurs dans DevOps

CAB MUST inscrire `containerd.io`, `docker-ce`, `docker-ce-cli`, `docker-buildx-plugin`, `docker-compose-plugin` et `docker-ce-rootless-extras` avec l’identité du dépôt Docker. CAB MUST inscrire `nvidia-container-toolkit` avec l’identité du dépôt NVIDIA Container Toolkit. CAB MUST associer `uidmap` à `docker-ce` du dépôt Docker avec une origine Debian propre au lien.

#### Scenario: Initialiser le catalogue APT

- **WHEN** CAB relève le catalogue APT d’une installation neuve ou existante
- **THEN** CAB MUST compléter les entrées absentes et le lien manquant de la fiche Docker CE du dépôt Docker
- **AND** CAB MUST préserver les métadonnées configurées et les reçus existants
- **AND** CAB MUST conserver la confirmation explicite pour toute opération système.

#### Scenario: Initialiser le catalogue GitHub

- **WHEN** CAB initialise le catalogue GitHub d’une installation neuve ou existante
- **THEN** CAB MUST inclure Dive depuis `wagoodman/dive` et Docker Compose depuis `docker/compose`
- **AND** CAB MUST préserver les fiches déjà configurées
- **AND** CAB MUST vérifier l’empreinte des artefacts Linux avant toute installation confirmée.

#### Scenario: Vérifier une archive de Dive dont le digest est absent de l’API GitHub

- **WHEN** la release `v0.13.1` de `wagoodman/dive` propose une archive Linux amd64 ou arm64 dont GitHub omet le digest
- **THEN** CAB MUST utiliser la somme SHA-256 du manifeste officiel correspondant à cette release et à cette archive
- **AND** cette règle MUST être limitée à ces artefacts.

### Requirement: Commande système de Docker Compose installé via GitHub

CAB MUST publier la commande système de Docker Compose et vérifier sa version après chaque installation ou mise à jour confirmée du paquet GitHub.

#### Scenario: Installer ou mettre à jour Docker Compose

- **WHEN** un administrateur confirme l’installation ou la mise à jour de `docker/compose`
- **THEN** CAB MUST exposer l’exécutable géré via `/usr/local/bin/docker-compose` et créer `/usr/bin/docker-compose` comme lien vers ce chemin
- **AND** CAB MUST vérifier via ce lien que `docker-compose --version` correspond à la release confirmée avant de déclarer l’opération réussie.

#### Scenario: Chemin occupé ou vérification en échec

- **WHEN** un chemin est occupé par un fichier ou lien tiers, ou le contrôle de version échoue
- **THEN** CAB MUST signaler l’échec, préserver les fichiers tiers et conserver l’activation précédente.

#### Scenario: Désinstaller Docker Compose

- **WHEN** un administrateur confirme la désinstallation de Docker Compose
- **THEN** CAB MUST retirer uniquement les liens qui désignent la copie gérée par CAB.

#### Scenario: Reprise confirmée de Compose détecté

- **WHEN** la copie autonome détectée et ses liens correspondent aux chemins standard et à l’état confirmé
- **THEN** CAB MUST proposer sa mise à jour et sa désinstallation dans le catalogue et dans Éditer Docker
- **AND** CAB MUST remplacer ou retirer seulement les chemins contrôlés, vérifier le résultat et restaurer la préimage si la mise à jour échoue.

### Requirement: Complétion administrative d’une sonde de prévol TED exclusive clôturée

CAB SHALL permettre au propriétaire natif d’une sonde TED exclusive clôturée de compléter administrativement son cycle à partir du reçu de refus attendu et de son reçu terminal d’origine.

#### Scenario: Complément sur les preuves du même RUN

- **GIVEN** une sonde clôturée avec un refus natif TED attendu et un reçu terminal concordant
- **WHEN** son propriétaire applique une prévisualisation récente dans le même SID
- **THEN** CAB ajoute un reçu de complétion dans le même RUN et conserve ses reçus, son état terminal et son identité natifs
- **AND** CAB n’émet aucun prévol ou effet de codage, de déploiement ou de publication

#### Scenario: Preuves ou protections incompatibles

- **WHEN** une preuve diverge, une source métier est présente, un effet est protégé ou l’identité est incompatible
- **THEN** CAB refuse la complétion sans altérer la clôture d’origine

#### Scenario: Application concurrente ou réponse perdue

- **WHEN** la même demande est présentée en parallèle ou relue après une réponse perdue
- **THEN** CAB retourne le même reçu de complétion, refuse une intention divergente et empêche un second complément sur le même RUN

### Requirement: Reprise documentaire d’une sonde TED clôturée sur preuve native

CAB SHALL permettre au propriétaire natif d’une sonde TED clôturée et complétée de constituer et d’archiver son dossier OpenSpec en vérifiant les preuves du même RUN.

#### Scenario: Contrôles de provenance et d’absence d’effets

- **GIVEN** la clôture native et le reçu de complétion d’une sonde concordent avec le refus attendu
- **WHEN** le propriétaire applique l’aperçu de reprise documentaire
- **THEN** CAB vérifie les preuves et les protections courantes, écrit les résultats des tâches et le rapport, et journalise l’archive dans le RUN d’origine
- **AND** CAB ne relance aucun prévol et conserve ses reçus d’origine

#### Scenario: Reprise documentaire concurrente

- **WHEN** une demande est répétée ou interrompue après l’écriture de l’archive
- **THEN** CAB retrouve le dossier concordant et le même reçu, et refuse un dossier divergent ou un effet non résolu

### Requirement: Observation du moteur Docker sur l’hôte CAB

CAB MUST présenter sur la page DevOps Docker un titre aligné sur DevOps Base de données et un bloc de style Projet, avec Éditer suivi de l’interrupteur 0/1. Le bloc MUST afficher le logo Docker avant son titre et utiliser les libellés et valeurs des blocs Projet pour les versions.

#### Scenario: Inventaire complet ou partiel

- **WHEN** CAB observe les paquets installés et configurés sur l’hôte
- **THEN** CAB MUST afficher leurs versions et positionner l’interrupteur à 1 exactement lorsque containerd.io, docker-ce, docker-ce-cli, docker-buildx-plugin et docker-compose-plugin sont tous installés
- **AND** CAB MUST distinguer la version de Compose autonome et l’état du service Docker de la présence des paquets obligatoires.

#### Scenario: Inventaire indisponible

- **WHEN** CAB ne peut pas déterminer les paquets installés
- **THEN** CAB MUST afficher l’indisponibilité et suspendre les actions dépendant de cet état.

#### Scenario: Suivi d’une opération Docker

- **WHEN** la dernière opération du moteur se termine avec succès
- **THEN** la carte Docker MUST masquer ce reçu et son identifiant
- **AND** CAB MUST continuer à afficher les opérations en cours et les échecs, et conserver les reçus dans son registre.

#### Scenario: Largeur du bloc à taille de fenêtre égale

- **WHEN** la fenêtre et les préférences de présentation sont identiques pour les pages Docker et Projet
- **THEN** la boîte extérieure du bloc Docker MUST avoir exactement la largeur du bloc Configuration de Projet en utilisant la même grille responsive
- **AND** CAB MUST réserver la même gouttière verticale dans les deux dispositions pour que la présence de la barre de défilement ne change pas cette égalité.

#### Scenario: Ordre de l’inventaire Docker

- **WHEN** la carte Docker affiche les informations de l’hôte
- **THEN** ses trois dernières lignes d’inventaire MUST être Docker Compose, Dive puis Drivers Nvidia.

#### Scenario: Etat et opérations de Dive dans Docker

- **WHEN** CAB lit l’état local de Dive
- **THEN** CAB MUST calculer DIVE depuis l’exécutable observé et afficher sa version, son absence ou l’état indisponible
- **AND** CAB MUST proposer les opérations confirmées depuis Éditer et conserver Dive lors du retrait du moteur Docker.

### Requirement: Opérations confirmées sur Docker et Compose

CAB MUST faire confirmer l’installation ou la désinstallation Docker dans un Overview et employer les moteurs APT et GitHub de CAB pour leurs opérations respectives.

#### Scenario: Installation du moteur

- **WHEN** un administrateur confirme l’installation Docker
- **THEN** CAB MUST activer la source APT Docker si nécessaire et installer les cinq paquets obligatoires
- **AND** CAB MUST installer Compose autonome via l’entrée GitHub docker/compose si demandé.

#### Scenario: Retrait du moteur

- **WHEN** un administrateur confirme le passage à 0
- **THEN** CAB MUST présenter les effets du plan APT et protéger les dépendances requises
- **AND** CAB MUST conserver Compose autonome, les données Docker, les comptes et les sources APT.

#### Scenario: Retrait de Compose autonome

- **WHEN** un administrateur confirme via Éditer le retrait de Compose autonome
- **THEN** CAB MUST employer le moteur GitHub pour retirer la copie gérée et préserver une copie tierce.

### Requirement: Intégration NVIDIA du moteur Docker

CAB MUST déterminer la présence des pilotes NVIDIA depuis les paquets hôte et afficher Drivers Nvidia avec Oui ou Non lors d’une observation fiable.

#### Scenario: Pilotes présents

- **WHEN** des paquets pilotes NVIDIA sont installés
- **THEN** CAB MUST ouvrir depuis Oui un Overview listant les versions des paquets APT associés
- **AND** CAB MUST installer la fiche APT nvidia-container-toolkit issue du catalogue lors d’une opération confirmée de provisionnement si le toolkit manque.

#### Scenario: Pilotes absents

- **WHEN** l’inventaire fiable ne contient aucun pilote NVIDIA
- **THEN** CAB MUST afficher Non et conserver le toolkit éventuellement présent.

### Requirement: Configuration idempotente du daemon Docker

CAB MUST fusionner les réglages gérés avec le contenu existant de daemon.json puis valider le candidat avant toute écriture atomique.

#### Scenario: Installation neuve

- **WHEN** aucune configuration Docker n’existe
- **THEN** CAB MUST initialiser syslog avec le tag docker-{{.Name}} et le mode non-blocking, et laisser Docker appliquer sa liste par défaut pour les registres non sécurisés
- **AND** CAB MUST configurer le runtime NVIDIA si le pilote est présent et le runtime disponible.

#### Scenario: Reprise et réapplication

- **WHEN** une configuration existe déjà
- **THEN** CAB MUST reprendre sa liste de registres non sécurisés et préserver les autres réglages hors périmètre
- **AND** CAB MUST éviter une réécriture et un redémarrage si la configuration résultante est identique.

#### Scenario: Ajustement à la liste observée

- **WHEN** la liste des registres non sécurisés évolue hors de CAB
- **THEN** l’éditeur MUST reprendre la liste lue dans le fichier de l’hôte
- **AND** CAB MUST relire la liste après un retrait confirmé d’une entrée existante.

#### Scenario: Activation en échec

- **WHEN** la validation ou l’activation de la configuration échoue
- **THEN** CAB MUST préserver ou restaurer la configuration précédente, selon l’étape atteinte, et rendre l’échec visible.

### Requirement: Reprise de Dive détecté localement

CAB MUST proposer dans le catalogue GitHub de mettre à jour et désinstaller Dive détecté, par confirmation de sa provenance et de sa préimage.

#### Scenario: Dive détenu par Debian

- **WHEN** dpkg atteste la propriété du paquet dive sur l’exécutable
- **THEN** CAB MUST retirer via APT ou installer via APT le .deb de la release GitHub confirmée et vérifiée
- **AND** CAB MUST refuser toute mutation de paquets hors du plan Dive.

#### Scenario: Binaire Dive autonome

- **WHEN** CAB reconnaît un binaire Dive autonome fiable au chemin prévu
- **THEN** CAB MUST permettre la mise à jour et le retrait sur le fichier confirmé
- **AND** CAB MUST refuser une préimage devenue différente et vérifier le résultat.

#### Scenario: Installation neuve de Dive

- **WHEN** un administrateur confirme l’installation de Dive absent depuis le bloc Docker ou le catalogue GitHub
- **THEN** CAB MUST télécharger le .deb GitHub de la version et de l’architecture confirmées, vérifier son empreinte et son identité puis l’installer via APT
- **AND** CAB MUST confirmer que le paquet possède /usr/bin/dive et que la commande retourne la version attendue.

### Requirement: Composition et bascule d’une génération TED Web partagée

CAB MUST construire les contributions compatibles sur une base Web attestée. Une incompatibilité de chemins, de préimages ou de dépendances MUST empêcher la composition des contributions concernées. L’effet atomique MUST comparer la génération attendue au portail actif et conserver un journal de reprise avec la base restaurable et les contributions.

#### Scenario: Deux RUNs partagent une seule bascule

- **GIVEN** les contributions de deux RUNs ont été validées pour la même base et le même consommateur Web
- **WHEN** la génération composée passe les contrôles de composition et que la base active concorde
- **THEN** CAB MUST effectuer une seule bascule atomique et attester la génération sur le consommateur actif
- **AND** le runtime installé et le schéma MUST rester identiques pendant la recette TED

#### Scenario: Une contribution échoue sur la génération commune

- **WHEN** un participant rejette sa contribution après un contrôle en échec
- **THEN** CAB MUST préserver les reçus du lot et empêcher le report depuis la génération rejetée
- **AND** la recomposition MUST omettre la contribution rejetée et exiger une nouvelle recette active pour les contributions retenues
- **AND** CAB MUST pouvoir restaurer et vérifier la dernière génération attestée si le portail devient indisponible

#### Scenario: Une interruption masque le résultat d’une bascule partagée

- **WHEN** le résultat d’une émission d’activation ou de restauration est indéterminé
- **THEN** CAB MUST conserver la protection du portail et réconcilier le journal avec la génération réellement servie
- **AND** CAB MUST retrouver le même résultat à partir de la même intention, sans réémettre un effet acquis

### Requirement: Téléchargements GitHub temporaires et nettoyés

CAB MUST télécharger les fichiers d’artefacts GitHub dans un espace privé dédié sous /tmp.

#### Scenario: Succès, échec ou interruption du worker

- **WHEN** une tentative se termine ou qu’un worker reprend une tentative abandonnée
- **THEN** CAB MUST retirer ses seuls fichiers temporaires sous /tmp après avoir exclu un autre téléchargement actif
- **AND** les installations actives et les reçus MUST rester disponibles.
