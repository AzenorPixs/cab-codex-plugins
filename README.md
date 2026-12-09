# Codex Approval Bridge — CAB

## Réservations du projet

Le menu **Projet → Réservations** affiche les baux actifs et leurs échéances
en temps réel. Les fichiers s’ouvrent dans un aperçu texte. Une session
renouvelle une réservation encore nécessaire après 240 secondes pour éviter
son expiration à 300 secondes.

Pour les nouveaux RUN de codage, chaque étape réserve les fichiers à
modifier et les ressources exclusives dès son ouverture. CAB restitue
ces baux sans notification au changement d’étape et à la clôture.
La lecture seule des fichiers reste libre.

CAB renouvelle les baux de fichier d’une écriture suivie dont le processus est
vérifié. Si un bail expire, le statut indique les chemins concernés.
Répéter `run_stage_begin` à la même étape avec `restart=true` et le lot
de fichiers nécessaire. Le lot peut changer dans le périmètre autorisé.
CAB conserve le RUN et reprend les écritures à partir de nouvelles empreintes.

Après livraison du change par un RUN de reprise, l’administrateur peut
rouvrir le RUN d’origine au point où il s’est arrêté. Ce RUN produit ses
contrôles et ses validations. La preuve de livraison est rattachée à l’étape
Publication avec le reçu et le RUN qui l’ont produite.


CAB prend officiellement en charge PostgreSQL17 et18 (Debian Trixie/Forky).
La référence est conservée sous /etc/cab ; voir [le parcours PostgreSQL](docs/postgresql.md).

TED peut qualifier le frontend et le runtime Python du paquet CAB dans une
copie privée du déploiement installé. L’adresse de prévisualisation sur
l’hôte montre le rendu de la recette. CABU installe la version publiée et
confirme la version effective du service.

Les règles de politique de version, l’adaptation des tags locaux et le suivi
du temps par change sont décrits dans les [opérations CAB](docs/platform-operations.md).

## CAB 3.2.8

Le contrôle MCP utilise d'abord l'API native de l'instance réellement raccordée,
avec reçu durable et blocage des effets indécis. Codex CLI a un profil distinct ;
les versions CLI GitHub et Desktop ChatGPT/APT sont séparées. CAB utilise les
accès OS effectifs sans imposer ni normaliser les modes POSIX existants.
Voir docs/platform-operations.md pour la première adoption des sockets.

Le codeur corrige en autonomie un contrôle de finalisation récupérable, sans
intervention SQL ni accord intermédiaire. Historique et reçus restent conservés ;
CAB exige une preuve nouvelle et expose les actions manquantes. Les critères
et la revue finale réservée restent protégés.

Arrêt MCP borné par politique et pidfd, avec escalade SIGTERM/SIGKILL seulement
à frontière sûre. Les versions connectées sont poussées en direct sur Agents
et dans le bandeau (boule et texte verts), sans rafraîchissement de page.
[Politique et capacités des relais](docs/mcp-stop-policy.md).

Les connecteurs utilisent un relais stdio stable et remplacent leur moteur à
une frontière sûre après CABU, sans rejouer les requêtes. Le reçu distingue la
reconnexion vérifiée d'une reprise native requise pour un ancien connecteur :
[parcours MCP](docs/mcp-reload.md).
Un catalogue non relu reste en attente sans redémarrage répété du moteur.
Après autorisation explicite, une liaison arrêtée peut être constatée déconnectée sans prétendre à une reconnexion.

Les nouveaux RUN déclarent un contrat de finalisation. CAB capture les reçus,
assemble le dossier, ferme les périodes/statistiques et clôture sur preuves sans
commande finale du codeur. Les décisions réservées restent explicites et les
preuves manquantes sont visibles. Contrat indépendant de l'outil de publication :
[parcours et API](docs/run-finalization.md).

CAB réévalue et clôture automatiquement les RUN normalement acceptés et archivés
sur preuves, sans rejeu. L'interface propose Réévaluer/clôturer, les diagnostics
de protection et Archives pour conserver les sessions CLOSED validées.

Les RUN directs historiques archivés disposent d'une régularisation explicite
sur preuves, sans réexécution ni reçus de tests reconstruits. Procédure et
protections : [opérations](docs/platform-operations.md).

CAB porte désormais le cycle statistique complet : STATISTICS.md locaux maîtres,
PG projection et historique, catalogue de tous les changes, inotify et rattrapage
aléatoire12–24h. Rapports individuels/globaux générés par le service, sans LLM ni
verrou fichier. Contrat et champs : docs/sgs-schema.md. Les descriptions2.x des
moteurs SGS autonomes ci-dessous sont historiques et ne sont plus applicables.

Une archive OpenSpec de remplacement peut porter les rapports de ses archives
prédécesseures dans `historique/`, avec leurs chemins d’origine et SHA-256
déclarés dans `historique/sgs.json`. CAB vérifie les copies et compte chaque
rapport une fois. Le reçu de retrait confirme la contribution historique dans
le global recalculé.


Les statistiques du change utilisent des périodes début/fin par RUN/SID : un
contexte actif par SID, bascule autonome, agrégation multi-RUN/multi-sessions
sans totaux partagés. Couverture incomplète : N/A, pas de rétroactivité. Parcours
et limites dans docs/platform-operations.md et docs/sgs-schema.md.


Plateforme système Debian pour les sessions de codage directes et pilotées.
Un seul cab.service, PostgreSQL indépendant, API Django/OpenAPI, suivi Web
TanStack/Electric sur le port TCP 8790 par défaut. L’agent de codage réalise et coordonne en autonomie ;
l’orchestrateur traite le cadrage initial, les exceptions et la revue finale.

Le paquet fournit le moteur et les clients `/usr/bin/cab`, les plugins légers
CAB/CCAB/CABU et les commandes. Après installation, ouvrir le parcours Web
local sur http://127.0.0.1:8790 et utiliser le code local obtenu par
`sudo cab bootstrap-token`. Aucune base CAB n’est créée avant validation Web.
Ne pas communiquer le code ou les mots de passe dans une conversation.

L’administration Web propose Agents, Base de données, Interface, Projets et
Serveur Web. CAB écoute par défaut sur toutes les interfaces disponibles.
Les paramètres Réseau de Serveur Web permettent de régler l’adresse d’écoute
et le port TCP. Le catalogue PostgreSQL crée les dossiers sous l’identité POSIX
configurée. Les réglages privés et origines Web sont propres à chaque hôte.
Administration → Projets reprend les réglages du JSON système et diffuse leurs modifications aux administrateurs via PostgreSQL et Electric.
Le menu DevOps donne accès à Base de Données, Docker, Frameworks, Langages et Tests. La rubrique Langages propose les pages Go, Java, Node, Python et Rust.
Le menu Modèles permet de parcourir par section les modèles AGENTS.md, CODING_RULES.md, DEVOPS.md et `.gitignore` fournis par CAB.
Dans chaque projet, **Changes** réunit les changes OpenSpec ouverts et archivés,
classés par dernière modification. Les données se mettent à jour sans recharger
la page. Chaque ligne propose une icône d’actualisation et son identifiant
ouvre une fiche pleine largeur.
Après archivage d’un change direct, `run.reconcile_archive` relocalise son
mandat à frontière sûre sans modifier ses identités, son gel ni ses reçus.

Documentation d’administration : [docs/platform-operations.md](docs/platform-operations.md).
L’architecture et les contrats 2.x ci-dessous sont conservés pour l’historique ;
ils ne constituent pas la procédure d’installation de la plateforme3.0.0.

Les fichiers des projets utilisent les droits de groupe prévus, dont `0770`.
Les secrets et configurations système gardent leurs permissions privées propres ;
les modes compatibles existants sont conservés.

## Coordination et bancs autonomes CAB 2.7.0

Les codeurs opèrent les déclarations, avis, vérifications et acquittements dans leur
mandat ; le parent traite les exceptions et la revue finale. Le transport cible les
codeurs, avec IPC broker inter-UID, provenance historique et transfert explicite.
Les accès partagés sont sérialisés par opération ; les pauses et effets incertains
restent protégés. Voir [le contrat](plugins/cab-approval-bridge/skills/approval-bridge/references/coder-coordination.md).
Le [profil SSH externe](plugins/cab-approval-bridge/skills/approval-bridge/references/external-execution.md)
permet les essais autonomes sur banc conteneur réservé, credentials locaux et reçus
sans rejeu, avec nettoyage vérifié avant restitution. Aucun shell hôte général.
La présence source et la qualification ne prouvent pas l’activation.

## Mandat autonome CAB

Les nouvelles missions pilotées suivent un cadrage initial et une revue finale.
Développeur et orchestrateur tranchent les choix nécessaires avant le codage.
Dans le mandat, le codeur réalise et teste sans validation intermédiaire.
Exceptions : hors change, hors cadrage, outil nécessaire absent, consultation web.
Les sources et tests sont liés par empreinte à l’acceptation finale ; la publication
requiert cette acceptation. Identités, isolation, réservations et reçus restent contrôlés.
Les anciennes descriptions unitaires concernent les RUN historiques ; le contrat
[autonome distribué](plugins/cab-approval-bridge/skills/approval-bridge/references/autonomous-mandates.md)
prévaut pour les nouvelles missions. Une présence source ne prouve pas l’activation.


La coordination directe et pilotée utilise un adaptateur commun,
`cab-session-coordination-1`, découvert sans démarrage de service. Le contrat
métier des prompts est maintenu dans son propre projet.

La clé HMAC locale du journal accepte les droits `0770` du groupe vérifié,
en coordination avec la normalisation DIU, sans accès pour les autres comptes.

CAB 2.5.0 comprend une interface de coordination des dépendances entre sessions ;
sa qualification isolée ne vaut pas activation de la distribution.

La projection de nettoyage évite les calculs répétés pour réduire la durée de maintenance.

Le nettoyage d’un change clos peut retirer sa copie statistique CAB tout en conservant son rapport source dans le projet.
Il conserve les approbations des autres sessions et les événements nécessaires à leur cohérence.

Le Web Monitor présente les sessions CAB directes et les RUN pilotés du même projet, avec leur mode et leur identité.

CAB coordonne un agent orchestrateur et un agent de codage OpenCode : mandats,
validations, accès aux ressources, reprise des échanges et suivi des sessions.
Il fournit aussi des statistiques et une file d’incidents utilisables en
session directe Codex lorsque ce mode est explicitement demandé.

## Référentiel du projet

Les changes, leurs exigences et leurs dépendances se vérifient dans
[OpenSpec](openspec/) et les fichiers de cadrage. Le registre CAB décrit
l’exécution des sessions ; il ne remplace pas ce référentiel.

| Document | Rôle |
|---|---|
| [AGENTS.md](AGENTS.md) | Règles de travail et autorisations |
| [PROJECT.md](PROJECT.md) | Objectifs et architecture |
| [TECHNICAL.md](TECHNICAL.md) | Contrats techniques |
| [BUILD.md](BUILD.md) | Installation, qualification et déploiement |
| [DEVOPS.md](DEVOPS.md) | Environnement local observé, généré par DIU |
| [DEVELOPMENT_MAP.md](DEVELOPMENT_MAP.md) | Navigation entre lots, changes et dépendances |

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

### Changelog des sources

L’Action Changelog ouvre l’étape 11 pour les changes de sources CAB.
Le journal est éditable pendant cette Action. Chaque entrée reprend le nom
du change, son horodatage et les modifications réalisées. Après publication
depuis un worktree, CAB compare le journal local au commit qualifié et
reporte les octets attestés si la copie locale peut être identifiée.

## Étape Nettoyage

RCAM et RCAMP qualifient les archives avec le même atelier de test sous
/tmp et valident le Nettoyage à l’étape 10 avant leur clôture.

Après Archivage, les nouveaux RUN nettoient leur atelier temporaire et vérifient la restitution des ressources de test avant Publication. CAB vérifie les reçus pour les bancs Docker et LXC utilisés. L’agent examine l’inventaire Git du projet et présente au développeur tout fichier qu’il propose de supprimer.

## Autonomie et atelier de test

Le profil TED `project-worktree` permet de préparer et tester sur l’hôte
l’ensemble du projet dans le worktree privé du RUN. Il couvre aussi les
commandes, les skills, les plugins d’agents et les autres sources. CAB
réserve les chemins d’écriture et atteste le report à partir de la révision
lue par les tests. Voir les [modalités du mandat TED](integrations/mandats/TED.md).

Avec le mandat **TED — Travail En Direct**, CAB qualifie le déploiement
local avant l’intervention et vérifie que sa version effective correspond aux sources.
Les essais s’exécutent depuis l’atelier du RUN sous /tmp et lisent le
déploiement réservé en lecture seule. Après réussite, le diff revu est
reporté dans la racine d’écriture autorisée, dont le worktree privé lorsque
CAB en a préparé un pour le RUN. Un candidat de paquet déjà admis peut être
requalifié sur ses empreintes après une mise à jour du moteur. Si le prévol refuse
le déploiement, CAB indique le motif, le repli en atelier et la version du
portail installé lorsque le prévol vise le paquet CAB.
Après le report, CAB vérifie à la clôture l’égalité des versions sur l’hôte
et dans les sources, selon la politique du RUN.
Les conditions et les commandes figurent dans le [mandat TED](integrations/mandats/TED.md).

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

CCAB propose une file FIFO par défaut, avec regroupement justifié des
incidents de cause commune. Le correcteur se coordonne avec les déclarants,
livre les correctifs nécessaires ou répond sans correctif avec les limites
constatées. Après réponse et clôture, les entrées traitées sont nettoyées,
individuellement ou par lot, sans attendre les autres.
La coordination ciblée avec le correcteur désigné est autorisée même entre
projets ; elle ne transmet que les preuves nécessaires et ne modifie pas les mandats.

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

## Installation et suivi3.0.3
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
d’actualisation demande un contrôle immédiat. L’état ouvre le résultat et les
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

Depuis un chat Codex ouvert à la racine d’un projet `READY`,
`cab prompt DOP --project-root "$PWD"` résout DOP. L’outil MCP
`project_read` consulte les métadonnées du même projet.

Si le compte CAB Codex a besoin d’un droit de consultation, un administrateur
le déclare une fois par projet et par compte. Utiliser l’identifiant du profil
CAB enregistré dans `actor_id`.

```sh
sudo cab call --admin project.codex_read.grant <<'JSON'
{"project_id":"identifiant-du-projet","actor_id":"identifiant-du-compte-cab"}
JSON
```

Le compte réutilise ce droit dans ses nouveaux chats sur le projet.
`project.codex_read.revoke` accepte les mêmes arguments pour le retirer.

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
fiche dédiée pour consulter ou modifier son Markdown. Le menu latéral ouvre
l’export des prompts et des mandats, puis la corbeille.

La page Export conserve deux destinations par administrateur dans PostgreSQL.
Les chemins par défaut sont `/var/lib/cab/exports/mandates` et
`/var/lib/cab/exports/prompts`. Si un dossier commun était enregistré,
CAB propose les deux sous-dossiers correspondants sous ce dossier. Sur la
Debian qui héberge CAB, chaque icône ouvre sa destination dans Nautilus.
Le navigateur peut demander d’autoriser l’ouverture. GNOME peut demander une
authentification pour accéder aux dossiers d’état protégés.

## Modèles

Dans **Modèles**, un administrateur peut adapter une section de `AGENTS.md`,
`CODING_RULES.md`, `DEVOPS.md` ou `.gitignore` et cliquer sur
**Enregistrer le Modèle**. Le bouton **Ouvrir AGENTS.md**, ou son équivalent
pour chaque fichier, ouvre le document intégral pour le consulter ou le modifier.
CAB conserve les personnalisations dans son état local.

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
