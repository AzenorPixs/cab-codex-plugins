# Codex Approval Bridge — CAB

Version : 4.32.0

## Composants

| Composant | Responsabilité |
|---|---|
| Contrôleur | Applique les décisions, les mandats et les protections des ressources |
| Broker MCP | Transporte les demandes et réponses entre OpenCode et CAB |
| Superviseur | Observe les sessions et leur progression |
| Web Monitor | Présente les RUN, les statistiques, les incidents et les archives conservées |
| SGS | Collecte et conserve les statistiques avec leur provenance |
| CCAB | Coordonne le traitement des incidents puis nettoie les entrées traitées |
| CABU | Prépare, applique et vérifie les mises à jour par transaction |

Les pages Sessions globale et par projet proposent des épingles personnelles.
L’onglet Épinglées réunit les RUN ouverts et archivés épinglés par le compte.
Dans Changes, l’onglet Épinglés réunit les changes ouverts et archivés
que le compte a épinglés dans le projet.

Les services conservent uniquement les données utiles à leur rôle.
Une décision, un accès et une permission native sont des objets distincts.
Une réponse réseau perdue ne permet pas de rejouer un effet ou une once.

Une interface expérimentale de boîte de dépendances est décrite dans sa
[référence](plugins/cab-approval-bridge/skills/approval-bridge/references/session-dependencies.md).
Elle ne prouve pas la notification native d'une session ni l'authentification
entre sessions du même compte ; son intégration reste en cours.

## Utilisation

Les plugins CAB, CABU et CCAB distribuent les skills, les commandes et leurs
références. Les modalités d’installation et les prérequis figurent dans
[BUILD.md](BUILD.md). Le [noyau du protocole](plugins/cab-approval-bridge/skills/approval-bridge/references/protocol-core.md)
et son [index](plugins/cab-approval-bridge/skills/approval-bridge/references/protocol-index.md)
décrivent le contrat applicable aux agents.

- `/CAB status` consulte l’état ; `--run <run_id>` cible un RUN.
- `/CAB start`, `/CAB run` et `/CAB resume` suivent les mandats de pilotage.
- `/CABU` lance la procédure de mise à jour et vérifie les composants actifs.
- `/SGS` donne accès au traitement des statistiques selon le mode demandé.
- `/CCAB` porte le mandat des correctifs CAB nécessaires sous SCM avec CICD, jusqu’à leur activation requise et vérification par le déclarant.

Pour une session Codex directe, demander explicitement CAB en mode direct.
SGS et le Web Monitor suivent alors cette session sans créer de session
OpenCode ou d’orchestrateur fictif.

CICDF et GITF préparent les changements admissibles du projet dans un
worktree de publication dédié. CAB vérifie son retrait après la fusion
locale, puis poursuit la livraison depuis le commit attesté.

### Messages visibles du LLM

Une fois le RUN rattaché, les messages affichent le prompt et les mandats
confirmés par CAB, par exemple `[SCM - CAB GIT TED NV]`. Dans un cycle à douze
étapes, `Étape N/12 — Libellé` suit le crochet. Avant de passer à la tâche
suivante, l’agent présente une ligne par action observée avec son état en tête
de ligne. Voir le [format dans le protocole CAB distribué](integrations/codex/cab/skills/cab/references/protocol-core.md#messages-visibles-du-llm).

### Publication Docker vers GitLab

CAB vérifie avant l’envoi si GitLab est antérieur à 19.6, si le build de
l’image est lié à BuildKit 0.32 ou ultérieur et si l’index source contient
une attestation au format artefact OCI liée à un manifeste de plateforme.
Si une condition manque, le reçu affiche le motif et CAB emprunte le
parcours standard. Si les trois conditions sont remplies, CAB vérifie le
support de `docker image push --platform` et publie le manifeste d’origine.
Pour une image multiarchitecture, l’Overview demande de choisir explicitement
la plateforme. Le reçu permet de comparer l’index local, la plateforme choisie
et le digest confirmé sur les tags GitLab.

Un reçu Docker GitLab incertain se vérifie dans l’Overview de GitLab. Une
fois sa protection levée par la réconciliation, une nouvelle demande peut
cibler cette forge seule. Si la liste OCI renvoie HTTP 404, CAB peut
confirmer l’absence à partir de l’API GitLab authentifiée et des deux
lectures des manifestes du même dépôt.

Pour une image historique qui n’a pas de reçu de build CAB, l’historique
Buildx peut établir le lien avec le moteur Docker embarqué si le résultat
porte le digest exact de l’index et que l’invocation du moteur est restée
la même depuis le build. Une version actuelle sans ce lien est insuffisante.

### Paquets système dans DevOps

**DevOps → Système** présente l’identité de l’hôte CAB, dont la distribution,
le noyau et l’architecture.

**DevOps → Système → Paquets** regroupe les synthèses APT, GitHub et Flatpak
dans trois blocs de même hauteur. Le titre de chaque bloc ouvre la page de
son moteur, et le compteur indique les logiciels installés du catalogue CAB.
Les administrateurs disposent des icônes Actualiser et Mise à jour à droite
de chaque titre. Elles ouvrent les mêmes parcours que sur la page du moteur.
Mise à jour reste grisée quand aucun paquet installé et géré par CAB n’est
éligible dans le catalogue du moteur.
CAB conserve aussi les inventaires APT et Flatpak
dans la table PostgreSQL `devops`. Si une collecte échoue, l’onglet affiche
l’indisponibilité de la source et conserve le dernier relevé réussi.
Flatpak utilise la route `/devops/flatpak/packages/flatpak`.

Sur les quatre pages Paquets, Maison ouvre l’accueil Paquets. Dans chaque
catalogue, l’action Éditer ouvre la fiche administrateur. Elle permet de
modifier le libellé et, selon le catalogue, les provenances et liens APT ou
les paramètres de release GitHub. Les identifiants des paquets restent fixes.
L’enregistrement de la fiche est indépendant des opérations système.

Les trois catalogues signalent les mises à jour disponibles dans la colonne
État et sur la ligne du paquet. Les commandes Actualiser et Mettre à jour
portent sur tous les paquets gérés du moteur. L’actualisation APT renouvelle
d’abord les index. CAB déclenche aussi une actualisation automatique à des
échéances aléatoires propres à chaque moteur, espacées de 24 heures au plus.
La bulle Mise à jour du bandeau donne accès aux parcours disponibles de CAB,
APT, GitHub et Flatpak. Les mises à jour de paquets sont soumises à confirmation
dans un Overview qui affiche les versions et les changements prévus.

La page APT présente le catalogue CAB et les dépôts de l’hôte dans deux
onglets. Codex correspond au paquet `chatgpt`. Dans l’onglet Paquets, le
formulaire accepte le nom exact du paquet et une liste de paquets liés.
Dans l’onglet Dépôts, le bouton « Ajouter un dépôt » précède « Actualiser »
dans l’en-tête et ouvre le dialogue de création de dépôt. L’installation inclut les
recommandations. La confirmation de désinstallation expose les paquets liés
retirables et les motifs de conservation. Une fiche de dépôt parcourt ses
index et affiche la clé de signature disponible. Dans l’onglet Dépôts, la première
colonne affiche le logo associé au nom du dépôt ou un pictogramme générique.
Les dépôts prédéfinis liés à Debian suivent le nom de code de l’hôte,
Trixie ou Forky, selon les suites publiées par chaque fournisseur.
Le tableau masque les suites des autres versions pour les familles concernées.
L’activation reste une action explicite qui vérifie la signature de l’index.
Debian Multimedia utilise le trousseau fourni par son paquet
`deb-multimedia-keyring`. Kubernetes et Caddy utilisent leurs suites propres. CAB propose le CDN
officiel de Kubernetes pour vérifier son index signé. Sur Debian 13 et
ultérieures, NodeSource propose les branches maintenues 22.x, 24.x et 26.x
via la suite nodistro. Ces dépôts fournissent le même paquet nodejs.
MariaDB Community 11.8 suit la suite Trixie du dépôt officiel, via le
miroir IRCAM. Claude Code utilise son dépôt APT officiel stable.

La page Flatpak affiche les onglets **Paquet** et **Dépôts**. NotepadNext
et Postman sont préconfigurés sur Flathub. Un administrateur peut confirmer
l’ajout d’un dépôt système signé et utiliser ce dépôt comme origine d’une
application. Le bloc Flatpak de la page Paquets affiche l’état réel du moteur.
Le même interrupteur est disponible juste après **Mettre à jour** sur la page du
catalogue Flatpak. Il ouvre l’Overview APT et Flathub. La désinstallation du paquet
Debian conserve les applications, leurs données et les dépôts. Lorsque le
moteur est indisponible, le catalogue reste consultable en lecture seule.


Le catalogue APT suit les composants Docker du dépôt Docker et le toolkit du
dépôt NVIDIA Container Toolkit. La fiche Docker CE associe `uidmap` à sa
source Debian. Dive et Docker Compose figurent dans le catalogue GitHub.

L’onglet Github conserve ses métadonnées et ses reçus dans la table
`devops_github_packages`. Un administrateur ajoute un dépôt par son URL et
choisit un artefact de release stable dont Github fournit le SHA-256. CAB
prend en charge les exécutables Linux et les membres d’archives tar.gz ou
zip. Les copies gérées sont accessibles par le chemin indiqué dans
l’overview, sous `/usr/local/lib/cab-github-packages`. Une désinstallation
retire le lien actif de la copie gérée et préserve les données du logiciel.
OpenCode suit uniquement les releases stables 2.x. Dans Actions, la flèche
circulaire **Actualiser** demande un nouveau relevé local et Github pour ce
paquet. Le nom du logiciel ouvre son overview et le nom du dépôt ouvre Github.
Pour relever une version, CAB demande la dernière release publiée et vérifie
ses métadonnées. Si elle ne correspond pas au canal ou à l’artefact, CAB
consulte les tags distants puis les releases ciblées. Le téléchargement de
l’artefact intervient au cours d’une installation ou d’une mise à jour confirmée.

Pour Docker Compose installé via GitHub, CAB crée le lien système
`/usr/bin/docker-compose` vers `/usr/local/bin/docker-compose`, qui
désigne sa copie gérée. CAB vérifie ensuite `docker-compose --version`
et signale tout conflit avec une commande tierce déjà présente.

### Changelog des sources

L’Action Changelog ouvre l’étape 11 pour les changes de sources CAB.
Le journal est éditable pendant cette Action. Chaque entrée reprend le nom
du change, son horodatage et les modifications réalisées. Après publication
depuis un worktree, CAB compare le journal local au commit qualifié et
reporte les octets attestés si la copie locale peut être identifiée.

## Alignement des branches Git

Dans le bloc Git, `main (n)` affiche le nombre de branches locales du projet.
Le parcours « Alignement des branches » présente les décisions une branche
à la fois. Il distingue les fichiers apportés par les commits des écarts
locaux et prévisualise la fusion. L’administrateur peut conserver la branche,
la fusionner puis la supprimer ou la supprimer sans fusion. CAB vérifie
la restauration avant de retirer la référence et le dossier du worktree.
Le choix « Supprimer sans fusion, sauvegarde incluse » efface cette copie
après le retrait vérifié. Une purge interrompue reprend depuis son reçu.


Le bouton « Aligner » ouvre l’inventaire. La sélection d’une branche affiche
les effets des choix avant la confirmation. Un change ouvert ou une session
en cours ou en pause protège sa copie. Le reçu permet de reprendre une
opération interrompue et de restaurer la sauvegarde dans une nouvelle copie.
Le compteur se rafraîchit lors des opérations Git et quotidiennement.

## Étape Nettoyage

RCAM et RCAMP qualifient les archives avec le même atelier de test sous
/tmp et valident le Nettoyage à l’étape 10 avant leur clôture.

Un RUN autorisé peut qualifier une image sur un banc Docker déclaré, réservé à sa tentative. Le reçu CAB lie la construction, le démarrage, le contrôle d’API authentifié et la restitution à la révision source testée. Voir la [configuration de qualification Docker](TECHNICAL.md#qualification-docker-sur-un-banc-réservé).

Après Archivage, les nouveaux RUN nettoient leur atelier temporaire et vérifient la restitution des ressources de test avant Publication. CAB vérifie les reçus pour les bancs Docker et LXC utilisés. L’agent examine l’inventaire Git du projet et présente au développeur tout fichier qu’il propose de supprimer.

## Autonomie et atelier de test

Les recettes Chromium et Firefox sur un banc Docker réservent les
navigateurs avec le banc. CAB vérifie le nettoyage de leur conteneur avant
de restituer les baux liés à cette tentative.

Les navigateurs locaux isolés disposent également d’une reprise CAB de la
restitution. Elle vérifie les reçus du passage, l’arrêt des exécuteurs et
l’absence de profils du navigateur dans l’atelier identifié.

Le mandat **TED — Travail En Direct** autorise les opérations du périmètre
validé dès son invocation. CAB établit le plan technique, expose la révision
sur l’hôte et vérifie le consommateur actif. La revue TED peut s’appuyer sur
ces preuves sans vérification navigateur de l’agent. Le report vérifie aussi
les préimages du projet. En cas d’échec, CAB protège les sources et vérifie
la restauration du service. Un adaptateur avec migration peut vérifier le
runtime et le schéma actifs et publier une projection PostgreSQL dans
Electric pour les champs publics.
Le retour peut retirer la projection reconstruisible après remplissage,
en préservant les données métier.

Avec le parcours TED concurrent, chaque RUN prépare et teste son candidat
dans un atelier privé. CAB ordonne les candidats prêts d’une même cible.
Une bascule à la fois peut être appliquée, vérifiée et reportée. Si les
sources du déploiement actif ont changé, CAB vérifie leurs préimages et
demande une nouvelle qualification quand la révision du candidat évolue.
Ce parcours couvre le Web et le runtime CAB sous schéma PostgreSQL stable.

Un RUN direct déclaré pour une recette TED privée se termine sur ses reçus
de test et la restitution de l’atelier. CAB génère le rapport du RUN,
scelle la clôture et archive la session, sans bascule du portail.

Le [mandat TED](integrations/mandats/TED.md)
détaille le prévol, les reçus et l’autorisation des chemins du paquet CAB.

Dans le change validé, l’orchestrateur décide, contrôle et valide ; l’agent de
codage réalise le travail avec les libertés accordées. Les lectures et
l’exploration sont autonomes dans ce périmètre. Toute écriture projet hors
atelier et tout accès web requièrent la validation prévue par le protocole.
Les actions hors change et les ressources supplémentaires relèvent du développeur.

CAB attribue au RUN un atelier sous `/tmp/cab/<projet>/.cab-tests/<change>/<RUN>/`.
L’agent peut y créer, modifier et copier des fichiers du change sans autorisation
supplémentaire, en préservant les espaces des autres sessions. L’atelier est
prioritaire pour les tests ; le codeur justifie le recours à LXC ou Docker
et l’orchestrateur tranche. Les résultats de tests sont soumis à sa validation.
Une extension compatible peut ajouter la lecture de cet atelier propre ; un
transfert vers le projet reste soumis à la validation de l’orchestrateur.

## Statistiques, incidents et nettoyage

Lorsqu’un RUN prévoit le retrait d’une archive OpenSpec, le Nettoyage attend
la reprise vérifiée des tâches validées et le reçu SGS avant de permettre
la publication du projet.

Le menu Projets donne accès au registre global des incidents des projets autorisés. Sa première colonne, « Projets », ouvre le registre du projet de la ligne. La recherche globale accepte aussi le nom ou l’identifiant du projet.

Dans le registre global comme dans chaque projet, l’onglet « En cours », affiché par défaut, contient tous les états sauf « Résolu ». L’onglet « Résolus » contient uniquement les déclarations résolues. Le tableau se met à jour lors d’un changement d’état. La recherche et la pagination s’appliquent à l’onglet sélectionné. L’identifiant ouvre une fenêtre en lecture seule contenant le résumé, les preuves, la prise en charge, la résolution et la déclaration complète.

Une coche verte signale les incidents résolus. Le résumé utilise l’espace laissé par les autres colonnes, avec une ellipse au-delà de trois lignes. La présentation compacte prend le relais quand les colonnes ne tiennent plus. Dans l’overview, le nom du projet ouvre sa fiche et un lien ouvre la session de codage associée au RUN lorsqu’elle existe.

SGS collecte les mesures natives disponibles, dont les tokens, le cache,
les modèles et la chronologie des rôles. Les mesures indisponibles restent
signalées comme telles. La vue Stats du Web Monitor lit SGS.

L’invocation explicite du plugin, du skill ou de la commande CCAB autorise les
correctifs CAB nécessaires : OpenSpec, code, tests, documentation, SCM/CICD
et activation CABU requise. Aucune confirmation générique supplémentaire
n’est demandée par correctif, fichier ou étape dans ce périmètre ; les
restrictions explicites et protections techniques restent applicables.

Chaque correctif CCAB doit être agnostique, résilient, idempotent, autonome
pour CAB et le LLM et permissif pour les variantes conformes. Le skill CCAB
décrit les règles et les preuves de qualification attendues.

CCAB propose une file FIFO par défaut, avec regroupement justifié des
incidents de cause commune. Le correcteur se coordonne avec les déclarants,
livre les correctifs nécessaires ou répond sans correctif avec les limites
constatées. Après réponse et clôture, les entrées traitées sont nettoyées,
individuellement ou par lot, sans attendre les autres.
La coordination ciblée avec le correcteur désigné est autorisée même entre
projets ; elle ne transmet que les preuves nécessaires et ne modifie pas les mandats.

Pour un RUN arrêté sur un blocage avec un worktree privé, CAB conserve
le bilan et le rapport statistique dans le change de ce worktree.

La clôture autorisée d’un change nettoie ses sessions puis ses données
opérationnelles, en conservant les pairs et les rapports métier requis.
Un RUN en cours est refusé au nettoyage. Une pause ou un incident technique
ne vaut pas clôture. La vue Archives montre les contenus réellement conservés
et permet leur suppression explicite par le développeur.

## Développement et maintenance

Les évolutions suivent le mandat SCM, les spécifications applicables,
les tests ciblés, le CI/CD puis CABU lorsque la distribution est modifiée.
Une qualification source, une publication et une activation se vérifient
séparément.

Le [CHANGELOG](CHANGELOG.md) contient l’historique des versions.
Les procédures détaillées restent dans les références du protocole ; ce
README présente l’utilisation courante du projet.

### Moteur Docker de l’hôte

**DevOps → Docker** relève les cinq paquets du moteur, Docker Compose autonome,
le service Docker et les pilotes NVIDIA. Le switch 0/1 reflète la présence des
cinq paquets et ouvre une confirmation d’installation ou de retrait. Le retrait
conserve les données, Compose autonome, les comptes et les dépôts. **Éditer**
ouvre les réglages du daemon et les opérations sur Docker Compose et Dive.
Les copies locales reconnues peuvent être mises à jour ou retirées depuis
CAB. CAB installe Dive via APT à partir du `.deb` de la release GitHub
vérifiée et contrôle la commande `/usr/bin/dive`. Le bloc reprend toujours
l’état observé de Dive. Les téléchargements du moteur GitHub transitent par
un espace temporaire sous `/tmp` et sont nettoyés après la tentative.

Sur une configuration neuve, CAB reprend la journalisation syslog, le tag
Docker et le mode non bloquant du DIU. Une installation neuve conserve le
comportement Docker par défaut pour les registres. Sur une installation
existante, CAB reprend la liste observée. Lorsque les pilotes NVIDIA sont présents, le provisionnement vérifie
le toolkit NVIDIA et configure son runtime. Le lien **Oui** donne le détail
des versions APT liées aux pilotes.

### Instances PostgreSQL de l’hôte

Sous **Instances**, **DevOps → Base de données** affiche les onglets Docker,
MariaDB et PostgreSQL dans cet ordre. PostgreSQL s’ouvre par défaut et présente
les clusters PostgreSQL installés. Docker et MariaDB indiquent « Inventaire non disponible ».
Maison ramène à la liste depuis chaque fiche. Le menu présente les clusters en
ligne. La ligne Instance(s) affiche le nom cliquable du cluster. Le lien cab
ouvre /devops/database/cab. Le bouton Éditer du bloc cab ouvre ses réglages
en lecture seule, avec Enregistrer grisé.
L’interrupteur 0/1 démarre ou arrête le service de chaque cluster. Une
instance arrêtée reste visible pour pouvoir être redémarrée. Sur le cluster
qui héberge CAB, l’interrupteur ouvre un Overview qui explique sa protection.
Le moteur protège aussi sa majeure PostgreSQL contre une désinstallation ou
un changement de dépôt. Pour une instance modifiable publiée par plusieurs
dépôts, le sélecteur Source dans Éditer ouvre le parcours de confirmation APT.

**Ajouter une instance de base de donnée** propose PostgreSQL 16 à 19 via APT.
La majeure détermine le paquet et la liste de sources. Saisissez le nom du
cluster. CAB propose 127.0.0.1 et le premier port libre depuis 5432, puis
revérifie les paramètres lors de l’ajout. Le moteur APT active le dépôt
sélectionné si nécessaire, installe le paquet avec ses recommandations et
ses paquets liés dans le catalogue, puis CAB démarre le cluster nommé.

Chaque fiche présente les bases dans un tableau avec leur nom, leurs
utilisateurs, leurs chemins, leur taille et leur disponibilité pour les tests
DevOps. La colonne Utilisateur(s) présente le propriétaire de la base et
les rôles de connexion ayant des droits propres à cette base, directs ou
hérités. Les administrateurs peuvent ouvrir Éditer sur chaque ligne pour
gérer les droits. Les accès nécessaires au compte applicatif de CAB sont
protégés. Dans **Éditer**, un administrateur peut transférer la propriété
et activer ou désactiver les drapeaux **DevOps** et **Protégé** d’une base
ordinaire, y compris sur l’instance CAB. La corbeille demande confirmation
pour une base ordinaire supprimable. Pour la base applicative CAB,
postgres, les modèles ou une base marquée **Protégé**, elle affiche le
motif du refus. L’adresse, le port et les rôles des autres clusters restent
administrables. À l’installation, CAB cherche le premier port disponible
à partir de 5432.

Sur une instance en ligne, **Ajouter une base de données** permet à un
administrateur de créer une base et son rôle dédié propriétaire. CAB met
le nom en minuscules et chiffre le mot de passe conservé. Le drapeau
**Protégé**, inactif par défaut, empêche la suppression depuis CAB.
Une modification de l’inventaire **DevOps** déclenche la génération du
DEVOPS.md général, puis celle des relevés des projets.

## Installation et suivi3.0.3
La page **Administration → Base de données** présente le compte PostgreSQL
`cab`. CAB crée ce compte au premier démarrage et l’utilise pour l’application,
les migrations, les sauvegardes et Electric. Lors d’une mise à niveau, le
paquet renomme `cab_app` en préservant les droits, les données et le slot Electric.

Une mise à jour du paquet par DIU/APT finalise aussi les plugins, skills et commandes
CAB des comptes configurés, sans second téléchargement ou réinstallation. Le suivi
Web propose les onze étapes et les tâches de chaque change, avec un détail par RUN.

La page /agents distingue les trois programmes et leurs transports MCP. Son
menu latéral utilise le catalogue PostgreSQL des agents et ouvre une page pour
chaque agent ; /agents conserve la vue d'ensemble. Les états d'exécution
restent observés en direct. Les
projets utilisent leur identifiant métier dans les URL, sans modifier leurs
identités internes ; voir docs/platform-operations.md pour la compatibilité.


Sous **Agents → Fournisseurs**, les URL ouvrent les sites et l’état ouvre le
détail du dernier essai de catalogue. Sous **Agents → Clés API**, le bouton
d’actualisation demande un contrôle immédiat. Le crayon ouvre l’édition de la
clé sélectionnée. L’œil affiche ou masque la clé enregistrée. Enregistrer une
nouvelle valeur conserve le fournisseur et remet la clé en attente de
vérification. L’état ouvre le résultat et les
mesures disponibles. La colonne **Dernière actualisation réussie** conserve
l’horodatage du dernier contrôle réussi. Chaque clé est aussi contrôlée à un
créneau aléatoire dans chaque fenêtre de quatre heures. L’aperçu OpenAI affiche
les quotas de fine-tuning par modèle quand le fournisseur les retourne.

L’accueil `/projects/<ID>` est la destination de la sélection d’un projet et
de sa maison ; les sessions sont accessibles à `/projects/<ID>/sessions`.
Les valeurs publiques de `project.env` sont mémorisées dans `projects` pour
un premier affichage immédiat. La relecture à la sélection et la surveillance
externe actualisent ensuite l’écran par Electric, sans bloquer l’affichage.
Le nom, la version et les types sont filtrés ; les secrets ne figurent
pas dans la projection publique. L’édition des identifiants reste réservée à
un administrateur authentifié.

La page **Forges** affiche toujours Git local, Forgejo, GitHub et GitLab. Une
forge sans cible de dépôt est indiquée **Non configurée**. L’administrateur
peut ouvrir sa configuration depuis la carte.

Dans l’Overview d’édition, l’interrupteur 0/1 active ou désactive la forge
pour ce projet. Une carte grisée indique l’état 0. CAB exclut cette forge
des accès distants et conserve ses réglages et ses reçus historiques.

Le premier commit effectué dans CAB initialise automatiquement en privé les
dépôts distants absents dont la forge peut attester l’absence. Le commit reste
en local. L’aperçu « Git local → Forge distante » présente le SHA, la branche,
les tags et la visibilité avant confirmation du premier push. Si le dépôt
manque encore, cet aperçu peut aussi demander sa création. Les cartes
indiquent l’état du dépôt et le résultat de l’initialisation.

La ligne **Tag** affiche les tags du dernier commit
de la branche observée, selon la même règle pour Forgejo, GitHub et GitLab.
Si la lecture est indisponible, CAB l’indique et conserve la dernière
observation valide lorsqu’elle concerne le même commit.

Dans **Configuration**, la corbeille permet à un administrateur de supprimer
les données CAB d’un projet. Cochez la purge obligatoire, choisissez
éventuellement d’effacer son dossier, puis vérifiez le récapitulatif avant de
confirmer. L’effacement du dossier est disponible pour une racine protégée
par les règles de confinement sous `projects_root`.

L’interface s’adapte aux différentes largeurs d’écran, en conservant sa
présentation de référence en 3840 × 2160. Sur écran contraint, les tableaux de
sessions et d’archives se réorganisent avec leurs libellés et leurs actions.
L’administration Interface propose six profils de résolution avec des multiplicateurs
globaux de taille et de police. En mode développeur, le bandeau ajuste les références
propres à chaque page ; les modifications sont synchronisées en direct.
La fiche projet présente également sa configuration et permet à un
administrateur de modifier ses valeurs publiques ou de choisir son dossier.

La mise à jour CAB peut être demandée par le MCP cab_update ou par le bouton
permanent de /administration/update. CAB conduit seul le job durable via
cab-update.service, hors du groupe du service actualisé, et retourne OK avec
la version uniquement après vérifications Debian, READY et finalisation.
Tout client CAB actif authentifié est admis pour cette seule opération officielle,
sans liste de comptes, commande arbitraire ou sudo client. Les reçus inconnus
restent protégés et ne provoquent aucune réinstallation automatique.

L’accueil vérifie la disponibilité GitHub en arrière-plan à partir d’un cache
partagé. Aucun contrôle automatique n’est rejoué dans les24h suivant le précédent ;
le prochain est tiré au sort dans les24h après expiration. Une version plus
récente confirmée affiche l’étiquette Mise à jour près de la version locale.
La page /administration/update montre les deux versions, force un contrôle
asynchrone à chaque ouverture et propose le bouton manuel permanent.

Le contrôle forcé administratif est l’exception explicite au cache automatique24h.

## Surveillance Git des projets

CAB surveille récursivement les projets enregistrés et regroupe les changements avant de réconcilier leur état Git. Administration / Git permet de régler les délais conservés en base : 7 secondes sans changement, 30 secondes entre analyses et 70 secondes d’attente maximale par défaut. Une seule analyse Git s’exécute à la fois.

Dans le bloc Git de Forges, le bouton « Initialiser Git » réapparaît après
le rafraîchissement si le dépôt a été purgé et que son répertoire `.git` est vide.

Le mandat GIT publie la version finale complète de chaque fichier admissible
effectivement modifié et qualifié par le RUN. Cela inclut les modifications
présentes dans ces mêmes fichiers avant la session. Sous NV, la branche est
publiée avec le numéro et les tags existants.

## Actions

Depuis un chat Codex authentifié auprès de CAB et ouvert à la racine canonique
d’un projet enregistré et `READY`, `cab prompt CGP --project-root "$PWD"`
résout CGP. La même voie de consultation donne accès à `LIST` et à tout prompt
actif, direct ou piloté. L’outil MCP `project_read` consulte les métadonnées du
projet par son identifiant. `project_state_observe` et le CLI natif
`cab call project.state.observe` observent son état avec l’identifiant interne.
Cette voie exige un profil Codex actif et s’applique aux projets historiques et nouveaux, y compris sans créateur Web, association
Web–Codex, rattachement ni grant individuel. La résolution fournit le texte,
la version, le SHA-256 et les métadonnées d’exécution du prompt. Les autorisations
d’ouverture et de reprise d’un RUN et celles des mandats sont vérifiées par leurs
opérations respectives.

CAB conserve l’historique des associations Web–Codex et des révocations.
Une révocation explicite sur un projet reste prise en compte lors du rattrapage
des anciens droits de lecture.

Un administrateur peut également gérer un droit manuel en utilisant
l’identifiant du profil CAB enregistré dans `actor_id`.

```sh
sudo cab call --admin project.codex_read.grant <<'JSON'
{"project_id":"identifiant-du-projet","actor_id":"identifiant-du-compte-cab"}
JSON
```

`project.codex_read.revoke` accepte les mêmes arguments pour retirer ce droit.

NCP et NCPP préparent un nettoyage du projet sur preuves, en direct ou en
piloté. DOP et DOPP peuvent proposer cette orientation après un repérage.
Le développeur valide les chemins et les effets de chaque suppression.

FCM et FCMP proposent des regroupements de changes OpenSpec archivés en
mode direct ou piloté. DOP/DOPP et GSCM/GSCMP y orientent si leurs
diagnostics relèvent un chevauchement. Chaque remplacement passe par son
propre RUN et produit un rapport SGS. Après un retrait approuvé, le
rapport global présente les contributions historiques sous le change
d’accueil.

RCF et RCFP rouvrent un change archivé, ou reprennent un change partiel,
pour refactoriser son périmètre. Ils exigent l’identifiant du change et
une validation du prévol de remise à zéro. Le nouveau RUN suit les
douze étapes sous NV. SGS génère à la clôture un rapport limité à ce RUN.
DOP et DOPP proposent cette orientation lorsqu’une reprise complète est
justifiée.

La barre principale ouvre le catalogue Actions avant Administration. Le bouton
+ de la colonne de gauche ouvre le formulaire d’ajout. Le menu dans le corps
donne accès à l’accueil, aux mandats et aux prompts. Chaque entrée ouvre une
fiche dédiée pour consulter ou modifier son Markdown. Le menu latéral
donne accès à la corbeille.

La page **Administration → Export** regroupe les prompts, les mandats et
les modèles. Chaque famille cochée propose une liste pour exporter tous ses
documents ou un seul. Les choix se combinent entre les familles. La page
conserve une destination par famille et par administrateur
dans PostgreSQL. Les valeurs par défaut pour les actions sont
`/var/lib/cab/exports/mandates` et `/var/lib/cab/exports/prompts`. Un réglage
commun historique fournit les deux sous-dossiers correspondants.

Le champ Modèles propose `integrations/templates` sous la racine du projet CAB
lorsque ce dossier est autorisé, et `/var/lib/cab/exports/templates` dans les
autres installations. La liste permet d’exporter les sept modèles exportables
ou un seul fichier. Les licences restent gérées dans CAB. Sur la Debian qui
héberge CAB, chaque icône ouvre sa destination dans Nautilus.
Le navigateur peut demander d’autoriser l’ouverture. GNOME peut demander une
authentification pour accéder aux dossiers d’état protégés.

## Administration des projets

Dans **DevOps → Projets** (`/devops/projects`), les chemins, les droits des dossiers et
ceux des fichiers non exécutables figurent à gauche. Le compte, le groupe,
les droits des fichiers exécutables et les extensions figurent à droite.
Les droits par défaut sont `2770` pour les
dossiers, `0770` pour les fichiers exécutables et `0660` pour les autres.
La liste par défaut `.sh,.bash` force le mode `0770`. Sur un écran
étroit, les réglages s’empilent. Le menu **Licence par défaut** propose
toutes les licences du catalogue. CAB initialise la préférence globale à
WTFPL en base, puis conserve le choix enregistré par l’administrateur.

L’enregistrement des réglages POSIX active la maintenance des deux chemins
explicitement configurés. CAB applique le compte, le groupe et le mode au fil
des événements et effectue une passe quotidienne à une heure aléatoire
tirée chaque jour UTC. **Réactualiser les droits POSIX**, à côté
d’**Enregistrer**, lance immédiatement la même passe avec les réglages
enregistrés. Lorsqu’une passe est en cours, le formulaire en affiche l’état.
Si les deux chemins sont
imbriqués, la passe part du chemin englobant. Les extensions configurées ont
priorité, suivies du mode de l’index Git puis du bit d’exécution observé pour
les fichiers non suivis. Les anciennes installations affichent les défauts
jusqu’au premier enregistrement de la politique.

Dans le bloc **Configuration** d’un projet, **Licence** figure après **État**.
Chaque licence ouvre son texte dans l’overview pleine page du catalogue.
Dans l’éditeur, `PROJECT_LICENCE` permet de choisir plusieurs licences à
côté du chemin du projet. Une sélection vide applique la licence par défaut
administrée dans CAB.

## Modèles

La mise à niveau conserve les données des catalogues et réconcilie la publication Electric après les migrations.

Dans **Projets → Modèles**, le tableau et les fiches lisent les fichiers
du projet. Chaque nom ouvre une fiche dédiée qui peut être ouverte directement
par son URL. La cartographie et la fiche
technique sont consultables jusqu’à 2 Mio. CAB crée les squelettes manquants,
filtre CODING_RULES.md d’après PROJECT_LANGUAGES et synchronise AGENTS.md et
.gitignore avec le modèle général par défaut. Un administrateur peut passer
l’interrupteur de chaque fiche à 0 pour modifier et enregistrer le fichier
local. Remettre l’interrupteur à 1 réactive la synchronisation après
confirmation si le fichier diverge du modèle général effectif. La confirmation
remplace définitivement les modifications locales.

Un administrateur peut aussi éditer BUILD.md, PROJECT.md, TECHNICAL.md et
README.md depuis leurs sections ou dans la vue intégrale. CAB enregistre le
fichier du projet et inscrit PROJECT_VERSION si elle est disponible. Un conflit
de révision conserve le brouillon.

Le relevé DEVOPS.md 0.9 du catalogue est le modèle général. À chaque
régénération, CAB reconstruit le relevé du projet depuis ce modèle et ses
données locales. La fiche DEVOPS.md affiche le SHA-256 du modèle utilisé.
La génération ne crée ni notes reportées, ni historique, ni sauvegarde.
Les rubriques PostgreSQL Client et PostgreSQL Serveur et les variables
PostgreSQL de test sont réservées aux projets dont PROJECT_DB inclut PostgreSQL.
Les cinq variables d’une base portent le suffixe de son instance et de son nom,
par exemple PG_HOST_CAB_DEVOPS. CAB ajoute les clés sous `# PostgreSQL de tests`, avec
une ligne vide avant la section, et utilise l’accès enregistré pour cette base.
Les clés existantes restent disponibles pour le nettoyage manuel. Les réglages LXC
restent accessibles dans **Administration → DevOps**.


La fiche **Licences** de l’espace Modèles ouvre le catalogue standard Forgejo.
Le menu affiche une sous-page par catégorie. L’icône d’accueil ramène au
tableau de toutes les licences. Le champ **Rechercher** filtre les noms du
tableau courant. Sélectionner un nom ouvre le texte intégral en lecture seule
sur presque tout l’écran. La colonne **Année** indique une origine documentée
ou la date à laquelle le texte est déjà attesté. La colonne **Site** donne
accès au site officiel ou à une référence vérifiée dans Wikipédia, SPDX ou
ScanCode.
L’ancienne adresse `/templates/license` redirige vers `/templates/licenses`.

L’accueil affiche les fichiers modèles distribués et le relevé DEVOPS, avec
les colonnes Nom, Révision, Version, Mots, Tokens, Horodatage et Actions.
Le lien Licences se trouve dans la colonne de navigation.
BUILD.md, DEVELOPMENT_MAP.md, PROJECT.md, README.md et TECHNICAL.md sont des
squelettes sans version. Lorsqu’une session CAB enregistre l’édition de la copie
à la racine d’un projet, CAB y inscrit son PROJECT_VERSION courant. Lors d’une
édition directe dans le dépôt, renseigner la version courante du projet.

Sur AGENTS.md, CODING_RULES.md et .gitignore, un administrateur peut modifier
le modèle ou ses métadonnées. Sur DEVOPS.md, **Ouvrir DEVOPS.md** ouvre le relevé
intégral et **Régénérer** actualise le relevé à la demande d’un administrateur. La fiche confirme
la réussite et la révision du tableau s’actualise sans rechargement, même
lorsque son onglet est en arrière-plan.
CAB tire une échéance de génération quotidienne, copie le relevé disponible
dans les projets où il manque et diffuse les nouvelles révisions via Electric.

Dans **CODING_RULES.md**, le panneau de section défile lorsque le texte dépasse.
Le champ **Variables de publication** contient les langages séparés par des virgules
pour la section sélectionnée. CAB enregistre les listes et le Markdown ensemble
dans PostgreSQL. Pour les autres modèles, CAB conserve les personnalisations
dans son état local.

Les deux tableaux affichent les onglets Actifs et Inactifs et la version
numérique à trois composantes déclarée dans le Markdown, ainsi que les nombres
de mots et de tokens estimés. Electric propage les changements de version,
de statut et de compteurs. Le bouton « Ouvrir » suivi du code sur la fiche donne
accès à l’éditeur intégral. Une suppression confirmée déplace
le document dans la corbeille. Le lien d’origine y ouvre une fiche en lecture
seule. La restauration remet le document dans Inactifs. La Corbeille
propose aussi une suppression définitive. L’aperçu indique les données à
purger et demande une confirmation explicite.

Chaque mandat possède une commande, un skill et un plugin. CAB installe
les composants dédiés dans les comptes Codex déclarés. La désactivation
les retire et la réactivation les réinstalle. CAB, CABD, CABU, CCAB et
PROMPT sont des mandats système protégés.

L’accueil prépare le cadrage d’un RUN avec au moins un prompt actif et des
mandats actifs facultatifs. CAB conserve les révisions retenues.

Dans Sessions, la colonne Étape affiche d’abord le nombre d’étapes validées, puis la dernière étape jouée. La valeur se met à jour automatiquement. Une étape dont la dispense finale a été validée, ou que le profil dispense explicitement, compte dans le total. Ainsi, un RUN sans publication demandée ou une revalidation d’archive terminée peut afficher 12/12.
Lorsque CAB archive un RUN au décompte vérifiable incomplet, le propriétaire le retrouve dans Épinglées et peut retirer l’épingle.

## Réactualiser une session

Dans Sessions, Réactualiser vérifie le rattachement, les étapes, la durée, le coût, les tâches, l’index Git et l’archivabilité. Chaque résultat ouvre son détail. OK ferme chaque vue.

Dans la vue de réactualisation, la déclaration CCAB apparaît uniquement après un échec confirmé. L’enregistrement dans le registre se fait depuis le formulaire.
