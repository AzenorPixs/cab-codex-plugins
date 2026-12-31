# TECHNICAL.md — Codex Approval Bridge (CAB)

Version : 4.31.12

## Catalogue des modèles de projet

Le migrateur PostgreSQL prépare la projection. L’installateur habilité réconcilie la publication Electric après la migration. Les reprises de preuve en clôture vérifient les entrées contre le commit livré et utilisent un atelier en lecture seule sur les sources.

Les métadonnées calculées sont conservées dans `project_templates` et
projetées dans `project_template_catalog` dans la même transaction.
La projection Electric contient uniquement le nom et les données de la ligne.
Le catalogue réconcilie les compteurs à partir des documents courants. La
révision protège les deux overviews et l’édition des fiches contre les
écritures concurrentes.

Le modèle DEVOPS.md 0.9 est conservé dans le répertoire templates de l’état
privé de CAB. Le démarrage écrit le contexte d’exécution dans l’état runtime.
Chaque relevé personnalisé conserve le SHA-256 du modèle utilisé et une
empreinte du bloc géré. Les SHA-256 des fichiers de chaque catalogue et
le dernier SHA-256 DEVOPS.md écrit par CAB sont enregistrés dans
`projects.template_hashes`. La transaction alimente la projection Electric
`project_template_projection` filtrée par projet. Elle exclut le texte des
documents et les variables de publication.

Le générateur DEVOPS rapproche le drapeau Devops par OID et nom avec le
catalogue des bases connectables des instances en ligne, puis intègre leurs
observations dans la révision du modèle général. Le relevé du projet
conditionne la reprise de PostgreSQL à PROJECT_DB. CAB ajoute les clés du
couple instance/base sous `# PostgreSQL de tests`, précédé d’une ligne vide, en une
écriture sous l’identité du projet et sous contrôle d’empreinte. Il conserve
les anciennes affectations et réserve l’accès enregistré à sa destination.

Le serveur accepte les chemins projet du catalogue pour le chargement direct
de l’interface. Les API restent responsables des droits de consultation et
d’édition. À la clôture, le producteur natif ted-host rapproche les événements
de recette, revue et report avec le reçu Git et les octets du commit d’origine.

La préférence de synchronisation d’AGENTS.md et de .gitignore est enregistrée
par fichier dans `projects.template_hashes` et diffusée par la projection
Electric du projet. En mode local, le réconciliateur ignore le fichier.
Le serveur vérifie la révision sur disque avant l’écriture et vérifie aussi
le SHA-256 du modèle général effectif avant une remise en synchronisation.
La confirmation d’un remplacement divergent n’ajoute pas de sauvegarde.

Le service observe les répertoires de projet avec inotify. Un changement
du modèle, d’une entrée d’inventaire ou du relevé local déclenche une
réconciliation. CAB construit le document à partir du modèle général courant
et des observations du projet. Le fichier précédent fournit l’empreinte de
préimage pour le remplacement atomique sous l’identité du projet.
Le relevé généré n’a ni Notes locales, ni historique, ni sauvegarde.

Le catalogue ouvre une fiche dédiée. L’ancienne route DEVOPS renvoie à cette
fiche. CAB reprend un relevé historique, modifié ou complété hors de son
bloc, même si les empreintes antérieures concordent. Un échec ou une écriture
concurrente laisse le fichier courant en place. La réconciliation restaure
la projection après un redémarrage.

Le catalogue et la fiche des projets lisent DEVELOPMENT_MAP.md et
TECHNICAL.md jusqu’à 2 Mio. La génération insère les observations des outils
de compilation dans leur rubrique Python.

Les administrateurs enregistrent BUILD.md, PROJECT.md, TECHNICAL.md et
README.md sous l’identité du projet après vérification de leur empreinte et
des réservations Git. TECHNICAL.md conserve sa limite de 2 Mio pour le
Markdown après insertion de PROJECT_VERSION. L’API borne séparément le JSON
et publie les métadonnées via la projection Electric du projet.

Administration → DevOps conserve les paramètres de test dans un fichier
d’état privé. Le provisionnement ajoute uniquement les clés manquantes sous
l’identité du projet et utilise la préimage de project.env. Un secret par
défaut est transféré seulement si la destination effective correspond aux
réglages DevOps. Les sondes des bancs restent distinctes du relevé de l’hôte.

CAB recense les fichiers Markdown et .gitignore à la racine du dossier
distribué. Le catalogue des licences dispose de ses propres routes et de sa
projection. DEVOPS.md est résolu dans l’état d’exécution et son SHA-256 est
calculé sur le contenu servi. Après une régénération manuelle, le frontend
signale la nouvelle révision aux autres onglets de même origine. Le flux
Electric et l’interrogation périodique maintenue en arrière-plan complètent
cette actualisation.

Le générateur DEVOPS reprend les sondes d’hôte et les collecteurs passifs de
DIU. Les outils de développement sont sondés sous le compte et le groupe
configurés dans DevOps → Projets. Le planificateur et la commande
administrative sérialisent leurs générations. Un remplacement atomique permet
de servir l’ancienne ou la nouvelle révision complète. La réconciliation
peuple PostgreSQL et la projection Electric après une interruption.
La copie sous l’identité du projet est publiée par création exclusive.

## Projection de l’état du projet

`PROJECT_STATE` est une métadonnée publique littérale de `project.env`.
La synchronisation CAB met à jour `projects.project_state` et les métadonnées
publiques du projet dans la même transaction, puis Electric expose la valeur
selon le filtrage existant. À la déclaration d’un projet READY et lors de la
réconciliation, CAB initialise la clé absente si un seul état est corroboré.
L’écriture conditionnelle compare la révision du fichier. CAB confirme le
résultat par relecture et journalise l’état avec la révision des observations.
La projection reste nullable et le diagnostic expose le motif d’attente.

L’observation retourne la valeur déclarée et les candidats à partir des
preuves actuelles. La transition est autorisée pour un codeur et un couple
départ-arrivée précis. CAB enregistre les empreintes des preuves, du fichier
avant écriture et du résultat attendu dans le journal du projet. Le reçu
permet la reprise idempotente et la projection ne déclenche pas d’autre
migration du fichier.

La convergence du catalogue calcule les quatre compteurs de publication et
de changes du projet. Elle conserve la révision, la couverture et les
identités vérifiables en PostgreSQL. Les reçus Debian vérifiés par SHA-256
alimentent le même inventaire par cible, paquet et version. L’observation
compte chaque couple paquet et version une seule fois, toutes forges confondues.
Les identités par dépôt restent disponibles pour l’audit. Elle
expose le minimum `verified_count` et le nombre de preuves historiques sans
cible corroborée `unbound_receipt_count`.
Les valeurs de publication affichées dans la projection `project_counters`
suivent `current_count`, calculé sur les inventaires complets des forges.
Les paquets sont uniques par nom et version et les images par digest.
Un total incomplet reste inconnu. La progression automatique compare le
jalon et l’empreinte de `project.env`. Une déclaration manuelle remplace le
point de départ sans écriture sur la même observation.

L’opération administrateur `project.publication.bind_historical_github`
atteste les reçus désignés. Elle vérifie l’identifiant du dépôt et au moins
deux livraisons d’ancrage de même signature. Le reçu CAB lie les versions,
empreintes, tags et identifiants de release observés. Le compteur applique
ce lien aux seuls reçus attestés et conserve les preuves des livraisons.

## Journal de publication des sources

L’Action Changelog de l’étape 11 contrôle le journal dans le répertoire
d’écriture du RUN, quelle que soit la procédure de travail. Le report
vers le dépôt principal vérifie séparément le blob attesté, la tête Git,
l’index commun et l’empreinte locale. Le reçu distingue ce report de la
projection des autres fichiers.

Les mandats GITF et CICDF dispensent le RUN de worktree privé obligatoire.
Le prévol applique les mandats effectifs, y compris après un ajout, et conserve
la provenance des worktrees déjà préparés. Le candidat de livraison intégrale
et les artefacts CICDF restent isolés par reçu. CAB matérialise l’arbre
de publication intégrale dans un worktree détaché dédié. Après avoir
attesté l’intégration locale à l’étape 11, CAB revient à l’étape 10 pour
vérifier le retrait du dossier et de l’enregistrement Git. La Publication
reprend sur le même reçu et le même commit.

Pour une publication Git sous NV, CAB réutilise le diff d’un worktree
déjà qualifié si la branche cible a avancé sans modifier ses chemins
métier. Le Changelog est validé sur la tête courante et les entrées de
l’index commun qui lui sont identiques restent admissibles. La publication
préserve les modifications hors diff et la version courante.

Avant Vérifications, une avance compatible de la cible est fusionnée dans
le worktree privé. CAB construit le résultat dans des index temporaires,
compare les préimages et la tête, puis constate les écritures obtenues.
L’API de commandes `run.worktree.reconcile_preview` montre les trois
versions d’un conflit textuel et, après proposition, le diff exact et
son empreinte. `run.worktree.reconcile_apply` applique ce candidat sur
le même RUN avec l’empreinte revue et la référence de l’autorisation.
Sur un worktree propre, l’aperçu peut proposer une avance directe dès le
prévol. Un objet `resolutions` vide demande l’application de cet aperçu.
CAB revérifie l’état propre, l’ascendance et la tête cible avant l’avance.
Les sources du dépôt principal et sa branche restent protégées.

Les commandes Git qui matérialisent ou restaurent les sources emploient
l’umask du worktree attesté. L’action de reprise `resume-worktree-verification-access`
consomme le rapprochement de base et les reçus de qualification en échec.
Sous verrou, elle vérifie la révision du RUN, rétablit au besoin la lecture
du groupe attesté sur les chemins concernés et rouvre le passage de
Vérifications du même RUN. L’ancien reçu de blocage demeure dans les
événements CAB. Une demande identique retrouve le résultat enregistré.

Le reçu de publication enregistre les retraits différés par une réservation
étrangère ou un écart local. Le moteur réévalue l'intention au cours du cycle
de clôture et après redémarrage. Le retrait reprend sur le commit livré,
avec les preuves de rapports et les contrôles d'identité du worktree.
CAB confirme la disparition de la branche, de l'enregistrement Git et
du dossier. Les reçus sans intention enregistrée restent soumis au
parcours d'alignement existant.

## Avancement des tâches d’un RUN

CAB lit tasks.md depuis la racine d’écriture autorisée. Un worktree vérifié
alimente une observation propre à son RUN. Le dossier principal continue
d’alimenter le catalogue et les sessions partagées. Electric invalide le détail
du RUN lorsque cette observation évolue, y compris à compteur identique.
L’archive d’une livraison vérifiée fournit les tâches après publication lorsque
le worktree est retiré ou que la copie principale ne contient pas l’archive.

## Baux de ressources

Une recette Docker peut déclarer Chromium et Firefox. Les clés des baux
dérivent du nom du banc et du navigateur. Le broker retire les ressources
de la tentative puis vérifie leur absence séparément. Le reçu durable de
l’opération lie ces preuves aux fences des seuls baux utilisés. Un reçu
incertain conserve les protections, même après l’échéance.

La reprise `reconcile-local-browser-leases` applique une preuve fraîche aux
baux Chromium et Firefox locaux du même passage. Elle recoupe la génération,
les reçus d’exécution locale, l’identité Linux des exécuteurs et l’atelier.
Le reçu conserve les références originales et rend la demande rejouable
sans effet supplémentaire. Les baux externes conservent leur protocole.

L’épinglage des changes conserve une projection PostgreSQL par compte,
projet et source OpenSpec. Electric reçoit un filtre d’accès au projet et
au compte. Le catalogue rattache l’épingle à l’archive lorsque l’identité
du répertoire ou la provenance vérifiée établit le déplacement. Une
archive homonyme conserve sa propre identité.

Le nouveau contrat TED réserve le déploiement actif et associe chaque
contrôle au consommateur observé, à son incarnation et aux empreintes
chargées. Le contrôle `live_check` vérifie les réponses métier. La revue et
le report relisent le témoin courant. Une restauration reste protégée
jusqu’à confirmation de la révision active revenue à sa préimage.

Dans le paquet CAB, l’autorisation administrative lie les fichiers Python
actifs à leurs préimages et à leur contenu approuvé. Les écritures sont
atomiques et limitées à ces chemins. Le portail expose un témoin de la
révision chargée et un verdict qui précise la cible de l’essai.

Le profil `active-web` relie la révision des sources à la génération Web
exposée par le service. Le build initial recoupe le contenu servi.
L’adaptateur publie la génération suivante par échange atomique et conserve
un point de restauration avec une intention durable. Le témoin HTTP porte
l’empreinte des ressources et la recette vérifie les réponses prévues par
l’adaptateur. La revue et le report exigent cette même révision active.
Un adaptateur avec migration fournit les empreintes du runtime et du schéma. CAB les recoupe avec celles du témoin HTTP pendant la recette et avant le report. Le journal de bascule conserve l’identité de l’opération et les marqueurs d’émission. Après interruption, CAB ne consulte que le statut de cette opération. La restauration vérifie à nouveau les trois composants.

Les adaptateurs déclarés sur l’hôte sont prioritaires. Pour le portail CAB,
la version et l’empreinte de l’installation vérifiée par CABU doivent
correspondre à une livraison de paquet vérifiée et rattachée à un seul
projet. Ce rapprochement s’applique aux installations CABU manuelles et
automatiques. Le prévol distingue une installation non vérifiable, une
livraison manquante et un rattachement étranger ou ambigu.

Les descriptions qui suivent au sujet des candidats s’appliquent aux
admissions historiques et aux qualifications isolées explicitement cadrées.

Pour un change frontend ou mixte, TED vérifie aussi le payload Web du
paquet. Le build de référence doit reproduire son empreinte. Les builds
du candidat s’exécutent sous l’UID du codeur dans l’atelier, puis CAB
associe leur empreinte à celle des sources frontend et Python. La page
de prévisualisation authentifiée expose seulement la capture qualifiée
de ce candidat. L’atelier et les rendus sont retirés au nettoyage.

La table PostgreSQL `resource_reservations` matérialise les baux actifs des
réservations Git et des baux d’opération ou de banc. Des triggers suivent les
transitions sources et la migration reprend les baux existants. Une Shape
Electric filtrée par projet projette les champs d’affichage. La surveillance
à la seconde traite les échéances et enregistre les avis. Au bout de 300
secondes sans renouvellement, le bail disparaît. Les effets à réconcilier
restent protégés dans leur enregistrement source.

Le profil de codage par tentative acquiert son manifeste dans un savepoint
avant les tâches de l’étape. La restitution des baux sources et la suppression
de leur projection sont transactionnelles. Le trigger émet les avis habituels
hors restitution de frontière. Le passage sortant est journalisé même si le
lot entrant reste indisponible. Le scellement de Clôture et la restitution
du lot de l’étape 12 partagent la même transaction.

Le balayage d’échéance conserve une observation signée par le contexte Git
du RUN avant de restituer un fichier de la tentative. La reprise compare
l’empreinte du fichier, le HEAD, l’index de session et l’entrée de l’index
commun sous les verrous CAB. Une différence identifie le chemin à
réconcilier. Les écritures suivies par un processus vérifié renouvellent
seulement les chemins qu’elles utilisent. Pour un ancien blocage compatible,
l’inspection et la reprise administratives portent un même digest et le reçu
BLOQUÉ initial reste dans l’audit.

La reprise après livraison vérifie le lien de reprise, la preuve Git,
l’archive et la présence du commit dans l’historique de la branche. Le
RUN original conserve son point d’arrêt et renaît dans une nouvelle
tentative de la même étape. La preuve de l’étape Publication porte deux
révisions distinctes, celle qualifiée par le RUN original et celle de
l’artefact livré. CAB rattache la clôture au RUN original avec cette provenance.

L’aperçu de fichier s’exécute sous l’UID du propriétaire du bail, borne la
lecture UTF-8 et exige un bail courant et une empreinte de contenu inchangée
pour une écriture.

La synthèse `runs.cycle_summary` conserve le nombre d’itérations, les bornes et
la durée du dernier cycle, ainsi que les cumuls des durées connues et leurs
ventilations CAB/Agent(s)/Attente. Les cycles interrompus mesurés sont inclus ;
les étapes parallèles ne sont pas additionnées. Les indicateurs de couverture
signalent les cumuls partiels. Le producteur temporel actualise cette synthèse
sous verrou et le flux Electric autorisé du RUN diffuse ce seul champ public.
Le Web utilise ces valeurs persistées ; les anciennes données manquantes
restent non observées jusqu’au rattrapage du producteur.

L’admission administrative session.git.inspect_preexisting / session.git.authorize_preexisting
porte sur les fichiers réguliers explicitement autorisés du mandat. Le CAS lie
RUN/SID, cadrage, révision, baseline, HEAD, index éventuel et empreintes entières.
L’événement ne modifie ni baseline, ni fichier, ni index ; la réservation native
revérifie l’état du chemin. Les contenus déjà modifiés dans l’index partagé,
les conflits, liens, réservations et frontières protégées restent refusés.
Un ancien statut dirty n’empêche plus un fichier réellement identique à HEAD
d’être réservé ; la capture historique n’est jamais réécrite.

Sous mandat GIT, CAB capture le contenu et l’empreinte de l’entrée de l’index
commun à la réservation. Une écriture qualifiée sur ce chemin autorise
l’indexation et la publication du contenu final complet. CAB contrôle les
écritures restant à indexer, compare l’entrée commune au prévol puis sous
verrou au commit et préserve le reste de l’index commun.

Le service expose la politique de versionnement dans `session.git.context`.
En direct, le codeur choisit la version et CAB enregistre ce choix à l'admission.
En piloté, `session.delivery.select_version` exige l'identité de l'orchestrateur
du RUN ; le moteur refuse un numéro non déclaré ou différent avant tout Git.
Les reçus de livraison conservent l'autorité et la version choisie.

Le centre administrateur utilise `cab_notifications` et les reçus immuables
`cab_notification_receipts`. Lectures et réponses sont transactionnelles et
idempotentes ; les questions ne portent aucune commande exécutable. Le flux
Electric `/api/v1/sync/notifications` reste authentifié et réservé aux admins.
`notification.create` crée un message ou une question (`request_id`, `title`,
`body`, `project_id` facultatif, `kind`, `choices` avec `id`/`label`). Le reçu
retourne l'`id` corrélé. `notification.receipt` consulte son état READ/ANSWERED
et la réponse sans recréer la notification. Les réponses sont accessibles au
producteur CAB autorisé ; leur prise en compte conserve les règles du mandat.
Le POST administrateur `/api/v1/notifications/clear-messages` retire uniquement
les lignes `message`, tous projets confondus. Les nouveaux reçus `CLEARED`
empêchent la republication de la même identité. La suppression et ses reçus
sont transactionnels. Le retour des identifiants retirés permet à l’aperçu
d’ignorer les lignes déjà purgées pendant que le flux Electric se met à jour.

## Architecture CAB 3.2.8

La version déclarée dans la configuration CAB est projetée dans PostgreSQL et diffusée par Electric pour le bandeau Web. Les réglages de DevOps → Projets sont projetés dans la ligne `projects` de la table `administration`. Leur flux Electric est réservé aux administrateurs et utilise une révision de la configuration effective. La politique POSIX enregistrée combine la veille inotify, l'observation des index Git et une réconciliation récursive quotidienne.
Le créneau UTC est tiré une fois par jour et persisté. Les demandes manuelles
et automatiques utilisent le même état d’exécution et le même parcours. Les traversées sont dédupliquées et bornées par l’identité du point de montage. Le service surveille le JSON canonique et reprend la projection après un échec.

Une autorisation administrative locale `finalization.host_check` permet de vérifier sur l'hôte une commande déjà cadrée dans un RUN direct. L'identité du propriétaire, l'empreinte de politique, les protections et un reçu explicite sont conservés ; l'exécution ordinaire reste isolée.

Le parcours de versions et migrations PostgreSQL est décrit dans
[docs/postgresql.md](docs/postgresql.md).

La table PostgreSQL `agents` conserve les identités, libellés et ordre des agents affichés. L'inventaire y associe les observations courantes sans y enregistrer les secrets des profils.

Le contrôle MCP utilise d'abord l'API native de l'instance réellement raccordée,
avec reçu durable et blocage des effets indécis. Codex CLI a un profil distinct ;
les versions CLI GitHub et Desktop ChatGPT/APT sont séparées. CAB utilise les
accès OS effectifs pour ses propres ressources. Le mainteneur POSIX intervient
dans les racines administrées avec une politique explicitement enregistrée.
Voir docs/platform-operations.md pour la première adoption des sockets.

FinalizationPlan.check_revisions versionne les contrôles ; les preuves CAB
portent leur révision. finalization.revise_check verrouille RUN/plan, contrôle
propriété/frontière/empreinte, ne remplace qu'argv et conserve l'événement complet.
Le statut expose next_actions/pending_operations sans exécution implicite.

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

La suppression du catalogue utilise deux points d’entrée administrateur,
`POST /api/v1/projects/{project_id}/deletion/preview` et
`POST /api/v1/projects/{project_id}/deletion`. La confirmation lie
l’administrateur, le projet, l’option disque et l’état présenté. La purge
des lignes et de leurs projections s’effectue dans une transaction
PostgreSQL. L’option disque exige une racine canonique appartenant au compte
du projet et située sous `projects_root`, sans chevauchement avec un autre
projet. Le worker agit sous ce compte. En cas d’effet disque incertain, CAB
conserve l’intention et bloque toute répétition avant réconciliation.

Le catalogue Changes utilise dans `changes` une ligne par identité OpenSpec
et des entrées séparées pour ses sources locales ouvertes ou archivées.
Les hashes par fichier incluent `STATISTICS.md` lorsqu’il existe. Seules les
données publiques sont transmises par Electric, dans la portée du projet.
La veille inotify et un créneau aléatoire par jour UTC réconcilient le catalogue.
Les événements OpenSpec alimentent la projection des tâches par projet. Un
rattrapage global couvre la perte d'événements. La surveillance des métadonnées
compare des signatures de fichiers établies après une lecture réussie.
Les RUN actifs et les clôtures historiques ont des balayages distincts.
La convergence MCP est réévaluée toutes les cinq secondes. Les files actives
de récupération et de contrôle natif conservent leur cadence.
La fiche récupère les données publiques du change depuis PostgreSQL. La route
peut préciser une des sources observées pour distinguer les archives homonymes.


Les statistiques du change utilisent des périodes début/fin par RUN/SID : un
contexte actif par SID, bascule autonome, agrégation multi-RUN/multi-sessions
sans totaux partagés. Couverture incomplète : N/A, pas de rétroactivité. Parcours
et limites dans docs/platform-operations.md et docs/sgs-schema.md.


Cible Debian amd64, PostgreSQL17/Trixie ou18/Forky, Python3.13 système (contrat Python>=3.12), Django6.1.3,
PostgreSQL17 et18, cluster local dédié. Les dépendances exactes sont dans pyproject.toml et
packaging/python-lock.txt ; frontend React/TanStack/TypeScript et Electric
sont verrouillés dans frontend/package-lock.json et le manifeste de runtime.

Un superviseur root porte l’API ASGI, workers, collecteurs, CCAB et Electric.
Les exécutions sont préparées et lancées sous l’UID du codeur, avec isolation
et autorisations du mandat ; aucun droit root n’est donné au client MCP.
Identités de pair Unix et jeton local authentifient les clients. Web : session
administrateur, CSRF et code local pour l’amorçage. Django porte les transactions
et règles ; Electric expose seulement les projections autorisées de sessions et de
métadonnées publiques des projets.

Les opérations passent par WAITING/INTENT/RUNNING et reçu durable corrélé.
Une réponse perdue demeure UNKNOWN avec ses baux ; aucun rejeu automatique.
Les reçus sont fsync en spool privé avant réconciliation SQL. Les ateliers
directs et pilotés sont attribués dans /tmp/cab/<projet>/.cab-tests/<change>/<RUN>.
Les sources et le déploiement TED sont exposés en lecture seule aux tests.
Les chemins temporaires et le dossier personnel de test sont dans l’atelier.
Les preuves durables restent hors /tmp et le Nettoyage vérifie la restitution.
Les RUN d’audit RCAM et RCAMP parcourent les étapes 1, 7, 8, 10 et 12.
La restitution vérifiée à l’étape 10 est requise avant leur clôture.

Configuration /etc/cab/cab.json, état /var/lib/cab,
socket /run/cab/cab.sock ; journald expurgé, niveaux configurables et SIGHUP
sans interruption de session. Voir docs/platform-operations.md. Les contraintes
2.x qui suivent restent des références historiques, pas des services à installer.

Les modes de création ne constituent pas des conditions d'accès. Aucun contrôle
numérique ni normalisation des modes existants n'est appliqué. L'OS décide les
accès ; identités de processus, types, liens et intégrité restent contrôlés.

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

## Qualification Docker sur un banc réservé

Un contrôle peut déclarer une commande `cab-docker-qualify` dans le plan de
finalisation. CAB n’invoque pas un programme de ce nom. Le moteur interprète
son second argument JSON comme une recette. Les contrôles ordinaires, y compris
le contrôle administratif local, continuent d’utiliser l’atelier isolé.

La recette indique `bank` (identifiant du profil attaché), `files` (chemins
relatifs autorisés), `dockerfile` (l’un de ces chemins), `port` du conteneur et
`path` de la lecture HTTP. `build_args` accepte des paramètres publics
facultatifs. Le champ facultatif `json_field` exige une clé dans la réponse
JSON de la sonde. Le contexte est copié depuis la révision du RUN avec les filtres
d’artefacts du transport CAB. Aucun socket Docker n’est monté dans l’atelier.

Réserver une ressource `docker:<nom-du-banc>` au RUN et à sa tentative. Le
profil local contient `id`, `kind: unix`, `resource_key` et `docker_bank`.
Le profil distant utilise le profil CAB SSH existant avec le champ
`docker_bank`. Le nom doit correspondre à la ressource déclarée. Le runner
SSH vérifie le type de conteneur attendu. Les identifiants SSH et les valeurs
d’authentification applicative ne figurent pas dans la recette.

Chaque hôte de banc déclare ses moteurs dans
`/etc/cab/docker-test-banks.json`, objet indexé par nom de banc. Chaque entrée
contient `socket`, `engine_id` (identité retournée par `docker info`),
`platform`, `mode` et `auth_headers_file`. Pour un moteur dédié, déclarer
le mode `rootless` ou le mode distant `isolated` et le label
`cab.test-bank=<nom-du-banc>`. Avec le mode `shared`, CAB utilise le socket
désigné depuis le service avec un verrou commun aux qualifications,
constructions et publications CAB qui ciblent le même moteur. Le socket
n’est ni monté dans l’atelier ni transmis au projet. Un banc SSH réservé
peut servir de repli après constat d’une tentative précédente sans effet
en cours. La réservation CAB s’applique aux opérations de CAB.
Les fichiers sont détenus par root et placés dans des répertoires non
modifiables par les comptes de codage. Le fichier d’en-têtes HTTP contient
un objet JSON d’identifiants applicatifs jetables, lisible par l’exécuteur
du banc. Employer des identifiants de test propres à ce service. L’hôte de
banc doit disposer du client Docker et de Buildx.

La recette crée un builder, une image et un conteneur nommés pour la
tentative. La sonde accède au port temporaire publié sur la boucle locale du
banc. Le runner n’exporte ni corps HTTP, ni en-têtes, ni sortie brute Docker.
Le reçu terminal atteste le nettoyage et permet la restitution du bail.
Une fin incertaine garde le bail protégé et conserve l’identité du reçu.

## Mandat autonome CAB

Le mandat TED réserve un déploiement local qualifié et conserve un point
de restauration privé. Le worker exécute les essais dans le répertoire
déployé sous l’UID du codeur avec un reçu corrélé à l’empreinte des fichiers.
La revue et le report vérifient la même empreinte. Les chemins source
reportés utilisent les réservations Git du RUN.
TED vérifie la version effective de l’hôte et celle des sources au prévol,
pendant la qualification et avant le report. Le report et la clôture des
nouveaux RUN TED préservent les versions. Un parcours de publication
autorisé peut ensuite changer la version source selon ses mandats.
Les RUN existants reprennent leur politique de clôture et leurs reçus.

Les nouvelles missions pilotées suivent un cadrage initial et une revue finale.
Développeur et orchestrateur tranchent les choix nécessaires avant le codage.
Dans le mandat, le codeur réalise et teste sans validation intermédiaire.
Exceptions : hors change, hors cadrage, outil nécessaire absent, consultation web.
Les sources et tests sont liés par empreinte à l’acceptation finale ; la publication
requiert cette acceptation. Identités, isolation, réservations et reçus restent contrôlés.
Les anciennes descriptions unitaires concernent les RUN historiques ; le contrat
[autonome distribué](plugins/cab-approval-bridge/skills/approval-bridge/references/autonomous-mandates.md)
prévaut pour les nouvelles missions. Une présence source ne prouve pas l’activation.



La réconciliation d’une annulation native accepte certains refus ultérieurs uniquement sur preuves complètes et frontière sans effet ; les autres appels restent bloquants.

Les reçus d’atelier acceptent le groupe DevOps vérifié en 0770/2770, sans droit pour les autres comptes ; les anciens reçus privés restent lisibles.
La CLI de dépendances expose `capabilities` sans écriture ni bootstrap.
L’adaptateur commun décrit propriétaires, opérations et limites de transport
dans [sa référence](plugins/cab-approval-bridge/skills/approval-bridge/references/session-coordination-adapter.md).

La clé HMAC locale du journal accepte `0770` lorsque son propriétaire et son
groupe sont vérifiés ; tout droit pour les autres comptes reste refusé. Les
clés privées existantes restent lisibles et les nouvelles clés utilisent `0770`.

Un plan de récupération ne garantit pas l'admission d'une libération : les
gardes restent applicables. Une lecture native tronquée qualifiée peut être
non mutante sans prouver le contenu complet lu.

La boîte d'avis de dépendances de CAB 2.5.0 utilise SQLite et des transactions
locales ; SGS vérifie ses liaisons natives et son transport a été qualifié sur
un serveur Codex isolé. Les processus d'un même UID ne sont pas authentifiés
cryptographiquement et l'intégration des prompts reste distincte.
Son contrat et ses limites figurent dans [sa référence](plugins/cab-approval-bridge/skills/approval-bridge/references/session-dependencies.md).

La projection évite les constructions répétées et mémorise localement les parcours, sans changer la portée ni les protections des autres RUN.

Le nettoyage protège les événements des identifiants partagés par une approbation conservée ; les reconstructions depuis le magasin sont marquées et ne rejouent aucune décision.

Le retrait SGS d’un change clos est borné au change, refuse les RUN actifs et conserve les sources ; les anciens relevés sont filtrés lors des imports ultérieurs.

Les RUN directs sont observés par une lecture SGS limitée à leurs identités et bornes, sans recalcul des événements statistiques à chaque rafraîchissement.

Le Web Monitor associe les RUN pilotés aux sessions CAB directes enregistrées dans SGS pour le même projet. Une source SGS indisponible ne masque pas les RUN pilotés ; les identités et les modes restent distincts.

Lors d'un redémarrage OpenCode, le suivi des processus suspend les effets puis
vérifie l'identité, la location MCP et les sessions avant de rouvrir chaque
RUN vérifié. Les reçus historiques et essais d'atelier sont examinés selon les
preuves de récupération ; aucune permission ou commande n'est rejouée.

Complément2.4.10 : les clés d’identité partagées ne retirent pas les valeurs appartenant aux RUN protégés. La réparation est additive, sur empreintes d’origine strictes, sans écrasement des progrès ni réactivation d’accès.

Complément2.4.9 : les dépendances de changes sont vérifiées dans OpenSpec et les cadrages applicables, jamais dans l’historique CAB. Un change archivé complété ne prouve pas une activation produit. La récupération5 est bornée au reçu signé et au registre projeté exact, puis retirée avant CABU final.

Complément2.4.8 : l’appartenance primaire aux RUN protégés prévaut sur les collisions secondaires historiques dans le nettoyage par lot. Les gardes de RUN contradictoire et de répertoire étranger restent exigées.

Complément2.4.7 : les approbations appartenant aux RUN protégés gardent leurs citations historiques opaques, sans mutation de décision ni empreinte. Les objets ambigus et données cibles restent contrôlés.

Complément2.4.6 : rétention des identités secondaires partagées sur le même
reçu avant application, récupération qualifiée helper6/runtime5 et transfert
réancré après projection vérifiée. Atelier prioritaire : le codeur justifie
LXC/Docker et l’orchestrateur tranche. Les suppressions statistiques explicites
ne réimportent pas leurs copies ; les sources métier restent intactes.

Complément2.4.5 : entretien explicite des anciens RUN fermés par lot, avec
liste de RUN protégés et inventaire authentifié de leurs contextes/aliases.
Le cycle conserve les gates, sessions partagées, rapports et statistiques
historiques ; une seule bascule, puis certificat/finalize/verify. Voir
[le nettoyage des RUN fermés](plugins/cab-approval-bridge/skills/approval-bridge/references/retired-run-cleanup.md).

Complément2.4.4 : l’atelier reprend les outils/interpréteurs/bibliothèques
locaux déclarés dans DEVOPS.md, avec préfixes et liens RO, catalogue/empreinte
actualisés et reçus sans rejeu. Les accès Docker/LXC/PostgreSQL/périphériques
gardent leurs voies CAB et réservations ; aucun secret ou socket de contrôle
n’est exposé. Voir [les ressources DevOps](plugins/cab-approval-bridge/skills/approval-bridge/references/devops-resources.md).

Complément2.4.3 : candidats après projection sous le répertoire privé de mise
à jour, fichiers600/dossiers700, SHA-256/tailles référencés dans le reçu HMAC.
Les anciennes écritures échouent sur l’empreinte avant incompatible. Après
application/absence, le reçu est compacté avant redémarrage et les candidats
sont retirés. Scope effectif et scope d’autorisation restent distincts.

Complément2.4.2 : onceAcknowledged/restoredAccesses sont des listes typées
lorsqu’elles sont des tableaux ; les booléens et identifiants des pairs sont
conservés. recover-preparation exige STOPPING sans entries/expectedPeers,
liaisons/clôture vérifiées et NativePID inchangé avant recapture des PID.

Correctif2.4.1 : le reçu propriétaire signé accepte au plus128Mio en lecture
et écriture. La recherche des identifiants littéraux utilise un automate à
transitions de repli, y compris pour les motifs imbriqués. Les fichiers déjà
aux empreintes après ne sont pas réécrits ; APPLIED exige toujours l’absence.

## Contrat CAB 2.4.0 — huit catégories validées

Contrat2.4.0 validé sous SCM avec CI/CD. Les preuves de qualification sont
conservées avec le change OpenSpec correspondant ; la publication et l’activation
sont vérifiées séparément par les reçus de livraison et CABU. Le numéro présent
dans ce document ne prouve pas la version chargée par un processus. Les
références héritées ci-dessous décrivent les versions antérieures ; le contrat
OpenSpec et le contrat distribué de la version effectivement active font autorité.

| Catégorie | Contrat adopté |
|---|---|
| 1. Autorité et autonomie | Dans le change validé, l’orchestrateur décide, orchestre, contrôle et valide ; le codeur réalise librement lectures, exploration et essais. Toute écriture projet hors atelier et tout accès web requièrent sa validation préalable. Toute action hors change et toute allocation de ressources supplémentaires nécessitent l’accord du développeur. Les ressources déjà allouées restent utilisables. Tous les résultats de tests sont soumis à validation de l’orchestrateur avant d’être retenus comme preuves. |
| 2. SGS | Service permanent, collecte native autonome Codex/OpenCode des deux rôles, sources des briques transmises directement, complément LLM limité aux faits absents. Modèle, fournisseur, niveau de raisonnement et changements horodatés ; chronologie, attentes, durées et tokens entrée/sortie/raisonnement/cache séparés, totaux natifs préservés. N/A motivé pour les mesures non exposées. Tous les rapports statistiques archivés sont importables avec provenance et déduplication. |
| 3. CCAB | File persistante et plugin/skill/commande. FIFO par défaut, lots de cause commune justifiés et réservés, coordination ciblée avec les déclarants y compris entre projets et résolution individuelle. L’invocation CCAB porte le mandat correctif CAB, OpenSpec et SCM/CI-CD/CABU nécessaires sans confirmation générique répétée ; mandats des déclarants et protections préservés. Réponse possible sans correctif avec limites. Après réponse et résolution, nettoyage individuel ou par lot sans attendre les autres entrées ; CCAB ne sert pas d’archive. Aucun nouveau chat imposé. |
| 4. CABU | Préparation à chaud, bascule minimale, reprise du même reçu, versions chargées vérifiées et retour des communications. Aucun rejeu d’effet ni de permission once. Une coupure brève se traite comme une interruption réseau avec reprise sur reçus. Chaque UID modifie uniquement ses données privées. |
| 5. Nettoyage et Web Monitor | RUN en cours refusé au nettoyage. À l’archivage ou à l’arrêt explicite pour dépendance insatisfaite : rapports durables, nettoyage OC puis données du change dans toutes les briques, avec préservation des pairs. Une pause ou un incident technique ne vaut pas clôture. Archives montre les données réellement conservées et permet leur suppression explicite par le développeur sans approbation CAB supplémentaire. Stats lit seulement SGS ; incidents encore nécessaires visibles dans CCAB. |
| 6. Distribution et connaissance | Chaque acteur connaît le contrat applicable avant son travail et après reprise/update ; rôle et version sont tracés. Skills, plugins et commandes restent cohérents et agnostiques des projets et machines. Le noyau compact renvoie aux références utiles sans relire tout l’historique. |
| 7. Temps, tokens et cache LLM | Préfixes stables, états différentiels, attente mécanique hors tours LLM, calcul local des identités/empreintes et compactage fondé sur le budget avec checkpoint durable. Gains de cache et latences mesurés par SGS, jamais supposés ; temps mural et temps agent concurrents restent distincts. |
| 8. Réalisation et livraison | Une version consolidée2.4.0 sous SCM, tests vitaux ciblés, cohérence OpenSpec et cadrages, commit/publication via CI/CD DIU puis CABU. Qualification source, publication et activation sont prouvées séparément. |

L’atelier commun est `.cab-tests/<change>/<RUN>/` à la racine de **chaque
projet**. Toutes les briques vérifient/créent `.cab-tests/` au démarrage pour
ce projet. Le codeur peut y créer, modifier et copier des fichiers du change
sans autorisation supplémentaire ; il ne touche pas aux ateliers des pairs.
Le sous-espace propre est vidé à la clôture, la racine reste présente. Les
liens symboliques ne doivent pas permettre de sortir de cet espace.

CAB direct est un opt-in explicite (« utiliser CAB en mode direct ») : une
session Codex réelle alimente SGS et apparaît dans le Web Monitor, sans
inventer de session OpenCode ni d’orchestrateur. Sa présence dans un dépôt
ne déclenche aucun RUN ni pilotage implicite.

## Architecture technique cible

SGS et CCAB sont des services systemd utilisateur distincts, en Python standard
avec SQLite transactionnel. Leur IPC Unix contrôle l’identité locale ; les
bases et curseurs restent privés. Les événements SGS portent un namespace
hôte/instance/projet/change/RUN/session/rôle, une identité stable et une
sémantique delta/cumulatif. Les curseurs avancent après acquittement durable.
Aucun corps de prompt ou de réponse n’est nécessaire à la télémétrie.

Les totaux natifs n’additionnent pas une seconde fois cache ou raisonnement
déjà inclus. Les compléments LLM ne doublent pas les compteurs natifs. Les
modèles forment des périodes horodatées. Un TTFT observé ne démontre pas une
durée de préremplissage interne au fournisseur. Une source absente ou partielle
reste explicitement telle, sans zéro fabriqué ni attribution arbitraire.

Le nettoyage multi-compte utilise des intentions authentifiées et des reçus
locaux. La clé du contrôleur ne traverse pas les UID. L’agent propriétaire
effectue ses écritures et réancrages, puis prouve l’absence des seules données
ciblées. Les identités, décisions et once ne sont ni réinitialisées ni rejouées.
Les lectures des révisions effectives par clé exacte utilisent la map brute ;
une révision de dossier déjà agrégée ne se propage pas une seconde fois à ses
fichiers enfants. La lecture source garde son plafond absolu2Mio et ses gardes
natives ; un plafond explicite ne supprime ni exclusions ni contrôle de SID.

## Références héritées et compatibilité antérieure

## Lecture des reçus legacy — CAB 2.3.10

L’effacement reconnaît les anciennes terminaisons COMPLETED sans nativeResult uniquement sous identité, empreintes, dates et accès libéré cohérents. Aucun résultat natif n’est inventé ; les cas incomplets et effets non terminés restent protégés. Voir [la procédure](plugins/cab-approval-bridge/skills/approval-bridge/references/change-erasure.md).

## Effacement multi-propriétaire qualifié — CAB 2.3.9

Un prévol sans effacement et une revue exacte lient tous les RUN/propriétaires historiques du seul change. Le gate final, le désarmement, les effets soldés et les pairs restent protégés ; les owners ne sont pas réécrits. Voir [la procédure](plugins/cab-approval-bridge/skills/approval-bridge/references/change-erasure.md).

## Consultations sans capacités — CAB 2.3.8

Les GET publics masquent les jetons des accès de travail sans modifier les états ni les réponses POST propriétaires. Les jetons restent uniquement en mémoire du processus local autorisé, hors transcript et rapports. Voir [le protocole](plugins/cab-approval-bridge/skills/approval-bridge/references/concurrent-runs.md).

## Adoption privée prouvée — CAB2.3.7

CABU reprend un registre cible privé sans manifeste seulement si ses octets
et les fichiers runtime connus correspondent à l’inventaire source validé
du même reçu. Sources et données existantes restent intactes ; un écart
conserve les deux états. L’adoption est liée au reçu, protégée par autorité,
idempotente et revérifiée après copie. Aucun droit implicite au démarrage.
Voir [la procédure](plugins/cab-approval-bridge/skills/approval-bridge/references/component-update.md).

## Reprise classique et preuves scellées — CAB2.3.6

CABU conserve le layout du reçu classique ou managed, arrête les services
résiduels et audite les brokers avancés vérifiés. Les sondes de port utilisent
un carrier lié exactement au générateur et aux identités, sans recopie modèle.
Deux once/captures distinctes et120s de fraîcheur restent exigées. Les reprises
CLI vérifient l’instance native et évitent un SID homonyme sur un autre serveur.
Voir [la maintenance](plugins/cab-approval-bridge/skills/approval-bridge/references/component-update.md)
et [les sondes scellées](plugins/cab-approval-bridge/skills/approval-bridge/references/historical-owner-boundaries.md).

## Reprises protégées après CABU — CAB2.3.5

CABU valide le lecteur cible sur une copie isolée avant migration, y compris
si l’ancien contrôleur refuse son registre. Il reprend le reçu historique
vérifié et respecte l’activité initiale des services au repli. Les originaux
et effets incertains restent protégés. Une cible historique différente du
paquet exige un second alignement après clôture vérifiée du premier reçu.
La sonde native ne scelle plus les sockets API tiers ; une paire pertinente
stable, les identités, le terminal et les vrais candidats restent contrôlés.
Voir [la maintenance](plugins/cab-approval-bridge/skills/approval-bridge/references/component-update.md)
et [la sonde](plugins/cab-approval-bridge/skills/approval-bridge/references/historical-owner-boundaries.md).

## Attribution des processus natifs — CAB2.3.4

La sonde de port distingue les ancêtres et le client interactif OpenCode par
preuves structurelles stables, sans exclusion par nom. Les candidats exposent
PID/startTime/PPID/comm/cwd relatif ; aucune lecture de cmdline/environ.
Deux sondes fraîches et la revue propriétaire restent nécessaires. Les captures
2.3.3 ne sont pas réutilisées ; inconnues et effets historiques restent protégés.
Voir [la procédure](plugins/cab-approval-bridge/skills/approval-bridge/references/historical-owner-boundaries.md).

## Frontières historiques — CAB 2.3.3

Retraite non exécutable des rejets d’ancienne génération/SID, corrélation des
mandats successifs et réconciliation des ports locaux après reboot noyau prouvé.
Deux sondes natives et revue propriétaire restent requises ; le résultat
historique n’est pas inventé. Skill/plugin/commande décrivent les étapes dans
[la référence distribuée](plugins/cab-approval-bridge/skills/approval-bridge/references/historical-owner-boundaries.md).
DEVOPS.md conserve son environnement local et suit le commit complet SCM.

## Rapports SGS isolés et compatibles — CAB 2.3.2

CHANGE produit son rapport sans récupération globale, avec preuves sur stdin,
verrou du répertoire et candidat adjacent exact. L’échec du delta séparé ne
retire pas le rapport réussi. Le suivi est initialisé avant les tâches, pour
codeurs et orchestrateurs distincts, puis alimenté depuis les sources disponibles.
Les rapports anciens restent à leur emplacement (--report) et gardent leur
structure, avec annexe si nécessaire. REPORT réserve le rapport et son candidat ;
l’orchestrateur appelle DELTA sous l’autorisation distincte du prompt. Les
identités d’agents restent libres et les périmètres de mesure restent ceux de SGS.


## Clôture des statistiques réutilisables — CAB 2.3.1

La capacité SGS livrée en 2.3.0 est archivée et qualifiée. La version 2.3.1
consigne sa clôture et aligne les versions distribuées, sans nouvelle capacité.
La tentative de delta global reste distincte du rapport individuel obligatoire :
un échec du seul global est signalé et ne bloque pas la clôture SCM. Les preuves
et résultats de livraison sont dans [la qualification du change](openspec/changes/archive/2026-11-05-add-reusable-project-statistics/QUALIFICATION.md).


## Statistiques de projet et de change — CAB 2.3.0

Le plugin CAB distribue le skill `sgs`, la commande `/SGS` en MAJUSCULES et
le moteur Python `scripts/cgpt-approval-bridge-sgs.py` avec `cab_sgs.py`.
Python 3.11+ et sa bibliothèque standard suffisent ; aucun service ni pilotage
n’est lancé. Le prompt commun SGS reste dans le référentiel indiqué par
DEVOPS.md du projet cible. Voir [le skill](plugins/cab-approval-bridge/skills/sgs/SKILL.md)
et [le schéma](plugins/cab-approval-bridge/skills/sgs/references/schema.md).

Une invocation manuelle de SGS régénère toujours le global depuis les archives
admissibles et le code actuel. Une session de codage produit/amende le rapport
individuel par CHANGE à l’archivage ou à l’arrêt pour dépendance, puis appelle
DELTA : si le global manque, aucune création ; s’il existe, seul le delta
vérifiable est appliqué. Une incompatibilité demande un SGS manuel, sans
reconstruction automatique. Les observations publiques CAB peuvent compléter
les preuves explicitement rattachées, sans lecture privée ni double compte.

Le Web Monitor affiche désormais une sixième brique **Statistiques** : version
du moteur et état Disponible, Indisponible ou Version divergente. Sa sonde
locale VERSION est bornée et mise en cache ; elle ne génère aucun rapport et
ne propose aucun bouton de démarrage ou redémarrage. Le jeu du moniteur
embarque les deux modules Python SGS, sans service supplémentaire.

La reconstruction explicite supprime l’ancien global avant recalcul ; un échec
laisse ce rapport absent. La publication du nouveau couple reste verrouillée,
transactionnelle et vérifiable. Les tests historiques ne sont pas rejoués.

## Nettoyage terminal des briques — CAB 2.2.40

Après clôture sûre et nettoyage OpenCode, l’orchestrateur peut effacer les
états du seul change dans controller, broker, supervisor et monitor. Le pilote
préserve les pairs, réancre le journal par HMAC et vérifie disque et mémoire
après une courte bascule de continuité, sans arrêter OpenCode. Le certificat
est conservé hors CAB avant finalisation ; les effets incertains restent
protégés. Voir [la procédure](plugins/cab-approval-bridge/skills/approval-bridge/references/change-erasure.md).

## Payloads générés et rapports structurés — CAB 2.2.39

Le contrat distingue syntaxe Bash et helpers embarqués, octets rendus et
templates, sérialisation JSON et construction effective. Il guide la reprise
sur un artefact déjà construit avec preuves fraîches, sans rejeu ni nouveau
droit. Voir [la fiche](plugins/cab-approval-bridge/skills/approval-bridge/references/generated-payload-validation.md).

## Diagnostics propriétaires autonomes — CAB 2.2.39

Skill,plugin et commande orientent vers des références courtes par cas :
sources courantes,policy réellement couvrante,formes de données,empreintes et
PENDING après retrait. Le décideur reste l’orchestrateur dans son change ;
aucune garde runtime ni permission élargie. Voir [le triage](plugins/cab-approval-bridge/skills/approval-bridge/references/owner-diagnostics.md).

## Préparation sans ambiguïté — CAB 2.2.39

La procédure explicite les révisions effectives par maximum des recouvrements,
y compris pour un enfant absent, et le transport scellé des scripts composés
même courts. Un refus natif segmenté conserve les gardes et suit le retrait
qualifié avant nouvelle unité. Aucune logique runtime modifiée. Voir
[la préparation](plugins/cab-approval-bridge/skills/approval-bridge/references/validation-submission.md#révisions-effectives-et-scripts-composés).

## Réponse de notification sous lease — CAB 2.2.39

La notification attend10s la réponse du contrôleur, sous sa lease15s, afin de
couvrir un contrôle natif dépassant l’ancien délai2s. Les lectures gardent2s ;
IDs, décisions, protections, retry et budgets sont conservés. MATCHED ne vaut
ni admission ni livraison. Voir [la reprise](plugins/cab-approval-bridge/skills/approval-bridge/references/technical-recovery.md#notification-et-contrôle-natif-lent).

## Résultat honnête de réconciliation — CAB 2.2.39

La réconciliation ne déclare plus une livraison rétablie lorsque le résultat
est non livré. ACK et persistance, terminal observé et livraison concurrente
sont distingués ; le non-rétablissement est FAILED dans le reçu et le registre.
Budgets/gardes/historique conservés, aucune notification ou décision implicite.
Voir [le contrat](plugins/cab-approval-bridge/skills/approval-bridge/references/technical-recovery.md#résultat-vérifié-dune-réconciliation-de-notification).

## Retrait Write V2 refusé — CAB 2.2.39

La projection native inclut write et rattache son reçu de rejet existant. La
preuve de retrait qualifie explicitement path/content sous permission edit,
sans conversion de schéma ni normalisation de digest. ACK204, identité exacte,
quiescence et deux frontières stables restent exigés ; parent/APPROVED et
protections sont conservés. Aucun rapport Pixs n’est écrit par ce correctif.
Voir [la procédure](plugins/cab-approval-bridge/skills/approval-bridge/references/approved-attached-shell-retirement.md#write-v2-refusé-sous-permission-edit).

## Accès dédié refusé avant émission — CAB 2.2.39

La récupération propriétaire peut retirer l’unique membre PREPARED/APPROVED
d’un accès dédié HELD non restauré/non quarantiné, sous rejet natif ACK204 et
deux frontières stables. Le parent reste inchangé ; release-access est ensuite
une décision et un reçu séparés. Aucun token exposé, input normalisé ou once
inventée. Voir [la procédure](plugins/cab-approval-bridge/skills/approval-bridge/references/approved-attached-shell-retirement.md#accès-dédié-à-un-seul-membre-refusé-avant-once).

## Libération propriétaire sans token dans le contexte — CAB 2.2.39

La récupération release-access lie le token/fencing en interne pour la libération
ordinaire d’un accès HELD non restauré/non quarantiné et aux membres terminaux.
Le propriétaire reste responsable des preuves et de l’issue ; les contrôles
natifs, l’empreinte de l’accès et les protections sont conservés. Aucun effet
ou bail n’est libéré par un GET. Voir [le contrat](plugins/cab-approval-bridge/skills/approval-bridge/references/recovery-policy.md#libérer-un-accès-après-perte-de-token-par-compactage).

## Notification stalled et sous-état — CAB 2.2.39

La recommandation de diagnostic distingue lease SENDING expirée, retry FAILED
en retard et notification jamais livrée. Une situation mixte/incomplète reste
diagnostique. La readiness et les gardes d’exécution ne sont pas levées ; aucune
récupération automatique n’est ajoutée. Voir [la procédure ciblée](plugins/cab-approval-bridge/skills/approval-bridge/references/technical-recovery.md#notification-bloquée--qualifier-le-sous-état).

## Retrait sur parent seulement référencé — CAB 2.2.39

La récupération propriétaire peut retirer un shell/edit refusé avant once dont
accessId référence un parent HELD unique sans membership effectif. Elle vérifie
le rejet natif ACK204 et deux frontières stables, sans rattacher l’enfant ni
modifier parent, historiques, révisions ou baux. Les inputs et fins de ligne
restent exacts ; aucune permission rétroactive. Voir [le contrat distribué](plugins/cab-approval-bridge/skills/approval-bridge/references/approved-attached-shell-retirement.md).

## Accord permanent de restauration ASK — CAB 2.2.39

Le développeur autorise durablement la révocation API bornée des grants natifs
protégés pour rétablir ASK déjà déclaré, sans nouvelle demande à chaque session.
Le correcteur coordonne le projet natif partagé et lie l’autorité au plan exact ;
frontière inactive, journal et préservation des autres droits/identités restent
obligatoires. Aucune suppression n’est implicite dans un audit ou CABU. Voir
[le contrat distribué](plugins/cab-approval-bridge/skills/approval-bridge/references/native-permission-grants.md).

## ASK effectif et revue ciblée — CAB 2.2.39

CAB audite les grants natifs sauvegardés en plus des règles de session avant
émission. Une maintenance partagée mandatée peut révoquer les seules entrées
protégées via API officielle, avec plan et reçu privé ; aucun redémarrage natif.
La revue propriétaire d’un terminal de lecture peut clore un enfant non attaché
référençant un parent HELD compatible, sans inventer une once historique ni
modifier le parent. Voir [le contrat distribué](plugins/cab-approval-bridge/skills/approval-bridge/references/native-permission-grants.md).

## Annulation native et mise en forme — CAB 2.2.39

La preuve d’annulation native qualifiée tolère les blancs légaux hors chaînes
d’un gabarit fermé, sans changer les données, appels ou retour. Les diagnostics
MCP complets sans effet restent des observations, jamais des autorisations.
La coordination peut converger vers CANCELLED sans rejouer l’annulation,
avec deux lectures stables et les protections existantes. Voir
[la voie propriétaire](plugins/cab-approval-bridge/skills/approval-bridge/references/autonomous-recovery.md).

## Lectures natives et retrait qualifié — CAB 2.2.39

Le contrôleur distingue les read V2 prouvés sans mutation des effets candidats
lors d’un retrait. Provenance dérivée par le client, lecture terminée,
executed=false, input borné et absence de troncature restent exigés. Les
appels inconnus ou mutateurs restent bloquants ; aucune garde de once ou de
parent n’est levée. Voir le
[contrat](plugins/cab-approval-bridge/skills/approval-bridge/references/approved-attached-shell-retirement.md).

## Retrait edit attaché avec historique annulé — CAB 2.2.39

Le retrait propriétaire admet aussi l’edit natif refusé sur preuve privée ACK204,
deux frontières stables et absence de once. Un historique d’autre SID n’est
admissible que CANCELLED sans native/nativeResult/once, même RUN/contexte/version.
Seul l’enfant est annulé ; le parent et ses protections restent identiques.
Voir [le contrat](plugins/cab-approval-bridge/skills/approval-bridge/references/approved-attached-shell-retirement.md).
Les gardes d’émission sur accès historique restent inchangées.

## Réconciliation propriétaire autonome — CAB 2.2.39

Dans le change autorisé, l’orchestrateur traite les réconciliations qualifiées
sans demander un accord humain supplémentaire. Il distingue page navigateur,
API authentifiée, infrastructure, résumé du RUN et garde de l’accès courant.
Voir [la procédure distribuée](plugins/cab-approval-bridge/skills/approval-bridge/references/owner-reconciliation.md).
Les anciens effets incertains restent protégés ; les unités indépendantes
peuvent continuer sous leurs gardes. Aucun changement moteur hors version.

## Récupération MCP sous accord permanent — CAB 2.2.39

Le développeur autorise durablement, dans un cycle CABU mandaté, la récupération
MCP globale bornée au reçu admissible exact : snapshot fraîche inactive et sans
permission partagée, coordination des locations, intention unique et contrôle
des identités/sessions/protections. Aucun nouvel accord par reçu dans cette
classe ; les cas hors cadre restent distincts. Voir la
[référence distribuée](plugins/cab-approval-bridge/skills/approval-bridge/references/mcp-pending-recovery.md).
Moteurs inchangés hors version ; le flag exact reste fourni par l’orchestrateur.

## Transitions brèves du RUN — CAB 2.2.39

Le pilotage reprend une décision ou une acquisition refusée par
`run-transition-in-flight` sur les mêmes identités après relecture autoritaire
et recontrôles. STABLE reste un instantané. La référence distribuée
[admission](plugins/cab-approval-bridge/skills/approval-bridge/references/admission-state.md)
précise la limite entre refus explicite et réponse perdue ; aucune once ni
exécution métier n’est rejouée. Moteurs et protections inchangés hors version.

## Décisions de pilotage 2.2.39

La [grille distribuée](plugins/cab-approval-bridge/skills/approval-bridge/references/pilot-state-matrix.md)
relie les états connus aux preuves et voies propriétaires, avec repli explicite
pour les cas inconnus. Le [parcours court](plugins/cab-approval-bridge/skills/approval-bridge/references/validation-submission.md)
distingue valeurs préparées, soumission littérale, décision, acquisition,
once et fin. Les moteurs et gardes restent inchangés ; l’orchestrateur demande
l’accès partagé au contrôleur au lieu de déduire HELD d’APPROVED.

## Transition broker et retrait NOT_ADMITTED 2.2.39

Une readiness broker temporairement indisponible renvoie503 et conserve le
PENDING ; une vraie incompatibilité de requête reste409. Un ancien terminal
NOT_ADMITTED natif avec préparation locale sans décision possède un retrait
propriétaire qualifié, sans accès ni effet, sur deux frontières stables et une
lecture exacte fraîche. Aucun terminal ou effet n’est rejoué, aucune décision
n’est inventée. Voir [la procédure](plugins/cab-approval-bridge/skills/approval-bridge/references/not-admitted-retirement.md).

## Retrait ciblé 2.2.39

Un shell approuvé mais refusé avant once peut être retiré par son orchestrateur
avec ACK204 natif exact et double frontière stable. Seule la coordination de
l’enfant devient CANCELLED ; le parent HELD, ses autres opérations, jeton/fencing,
baux, révisions et APPROVED restent conservés. La reprise utilise un mandat neuf.
Voir [la procédure distribuée](plugins/cab-approval-bridge/skills/approval-bridge/references/approved-attached-shell-retirement.md).
Aucun changement du RUN métier par le correcteur ; qualification, publication
et activation restent distinctes.

## États CAB et fichiers projet

Les fichiers de projet conservent leurs droits existants, notamment 0770 après DIU.
Le contrôleur, le superviseur et les reçus de rejet utilisent désormais
`<home exécution>/.local/state/cab-approval-bridge/<SHA256 du workspace résolu>/cgpt-approval-bridge/`.
Les nouveaux répertoires et fichiers CAB sont en 0770 ; les anciens modes compatibles restent utilisables. La racine optionnelle
`OC_Codex_RUNTIME_STATE_ROOT` (alias historique `OC_CGPT_RUNTIME_STATE_ROOT`
seulement si le nom principal est absent) remplace `.local/state` ; elle doit
être absolue, hors projet et protégée. Le broker conserve son magasin de profil
hors projet. `/status` expose `runtimeStateDirectory` ; ne pas deviner ce chemin.
Seul le verrou public de coordination reste dans le projet en 0770, pour
exclure une ancienne instance ; il ne contient aucune décision ou secret.

Le premier CABU depuis2.2.6 vérifie le registre source et le transcript des
validations actives, puis copie les seuls états CAB connus sans changer les
anciens fichiers. Le reçu `cab-private-state-migration-v1` garde explicitement
la continuité LEGACY, sans certificat source inventé. Le contrôleur démarre
avec les mutations et permissions suspendues ; CABU vérifie versions, identité
native, RUN, opérations et once, puis active le reçu exact de façon idempotente.
Une interruption après copie reprend en avant avec le même reçu et le même
stockage privé ; revenir aux anciens fichiers de projet est interdit. Les
anciennes protections incertaines restent en place, sans once ni commande rejouée.
Les mises à jour suivantes utilisent de nouveau le transfert certifié ordinaire.


## Récupération autonome 2.2.39

Les frontières PENDING sans contexte et terminal de lecture sans reçu once
possèdent des actions propriétaires distinctes. La restauration ne décide pas ;
la clôture du terminal garde explicitement l’autorisation native non prouvée.
Aucune commande ni once historique n’est rejouée. Les mêmes identités et reçus
survivent à la perte de réponse et au redémarrage.

Dans le périmètre validé du change, l’orchestrateur décide, revoit et valide ;
l’agent de codage réalise le travail. La décision humaine est réservée à une
extension hors périmètre. Les diagnostics, revues bornées et récupérations
qualifiées sont décrits dans
[autonomous-recovery](plugins/cab-approval-bridge/skills/approval-bridge/references/autonomous-recovery.md).
Ils conservent les historiques, permissions once et protections incertaines.
Les ports anciens peuvent être réconciliés sur deux sondes natives sans
inventer leur exit ; un ajout de ressource disjointe garde les anciens jetons
et générations. Le helper utilise Node, Linux /proc et getconf de libc-bin,
déjà fourni par Debian ; aucun paquet ni droit système supplémentaire ajouté.


## Continuité et réconciliation 2.2.39

Le [contrat de continuité](plugins/cab-approval-bridge/skills/approval-bridge/references/transport-continuity.md)
décrit les checkpoints de validations/décisions, le curseur des observations
et le transfert contrôlé. Ces sidecars privés restent distincts du registre
historique et des statistiques. Les tests locaux HTTP de reprise et de
transfert sont distincts de la qualification globale et de toute activation.

## 1. Objet

La maintenance 1.10.7 distingue `expectedUid` (processus broker/OpenCode) des champs privés optionnels `artifactOwnerUid` et `directoryOwnerUid`. Les valeurs sont limitées aux UID de l'acteur ou du broker ; le groupe, les droits et les empreintes restent exacts et aucun artefact broker n'est écrit en mode reuse-readonly.

`POST /runs/<run_id>/validation/reconcile` accepte `recoveryId: null` pour le job courant en PAUSE. Une soumission unique et un PENDING natif corrélé, sans effet/permission, créent atomiquement un propriétaire et une opération REJECTION_ONLY. Un timeout -32001 exige un polling du même identifiant ; une décision autre que rejected reste refusée. Le profil de prévol historique conserve ses gardes.

Après premier reçu générique recoveryId=null, les anciens lecteurs exigeant un identifiant de récupération textuel refusent le registre. Un retour à ces lecteurs nécessite une réconciliation/conversion explicitement autorisée ; aucune restauration d'un ancien registre ne doit effacer les décisions nouvelles.

Ce document décrit le fonctionnement technique de CAB. Il complète `PROJECT.md` sans reprendre son cadrage fonctionnel et `BUILD.md` sans traiter du packaging ou de la publication.

Avant `/locks/attach`, le contrôleur vérifie l'identité de l'accès et recherche la fin native corrélée des opérations non résolues. Une preuve absente ou divergente refuse le rattachement et conserve la protection ; une fin avec code non nul ne prouve pas une réussite métier. La libération `RECONCILED` existante annule les opérations préparées rattachées et invalide leurs validations non consommées. Vérifier les effets et protections avant cette libération ; une réservation de test distincte ne remplace pas l'accès libéré.

Le déroulement d'une session orchestrateur–agent de codage et ses contrats
de pilotage sont regroupés dans `plugins/cab-approval-bridge/skills/approval-bridge/SKILL.md` et son index `references/protocol-index.md` à la racine du projet.
AGENTS.md conserve les règles générales et impose cette référence aux sessions
pilotées ; le présent document reste le cadrage technique des composants CAB.

## 2. Arborescence technique

```text
CAB/
├── .agents/plugins/marketplace.json
├── plugins/cabu/
│   ├── .codex-plugin/plugin.json
│   └── skills/cabu/SKILL.md
├── plugins/cab-approval-bridge/
│   ├── .codex-plugin/plugin.json
│   ├── skills/approval-bridge/SKILL.md
│   ├── skills/approval-bridge/references/ # noyau et procédures conditionnelles
│   ├── skills/coding-session-statistics/SKILL.md
│   └── scripts/
│       ├── cgpt-approval-bridge-controller.mjs
│       ├── cgpt-approval-bridge-job-context.mjs
│       ├── cgpt-approval-bridge-continuity.mjs
│       ├── cgpt-approval-bridge-recovery.mjs
│       ├── cgpt-approval-bridge-shell-lifecycle.mjs
│       ├── cgpt-approval-bridge-efficiency.mjs
│       ├── cgpt-approval-bridge-model-policy.mjs
│       ├── cgpt-approval-bridge-runs.mjs
│       ├── cgpt-approval-bridge-import-observations.mjs
│       ├── cgpt-approval-bridge-observation-statistics.mjs
│       ├── cgpt-approval-bridge-statistics-maintenance.mjs
│       ├── cgpt-approval-bridge-resource-coordination.mjs
│       ├── cgpt-approval-bridge-statistics.mjs
│       ├── cgpt-approval-bridge-process-lifecycle.mjs
│       ├── cgpt-approval-bridge-registry-lock.py
│       ├── cgpt-approval-bridge-supervisor.mjs
│       ├── cgpt-approval-bridge-supervisor-context.mjs
│       ├── cgpt-approval-bridge-prompts.py
│       ├── cgpt-approval-bridge-reset.py
│       ├── cgpt-approval-bridge-healthcheck.mjs
│       └── cgpt-approval-bridge-opencode-sse-client.mjs
├── src/
│   ├── cgpt_approval_bridge_server.py
│   ├── cgpt_approval_bridge_router.py
│   └── cgpt_approval_bridge_journal.py
└── .codex/commands/{CAB,CABU}.md
```

`.codex/commands/CAB.md` est la définition versionnée de la commande Codex
`/CAB`. Elle n'est ni un serveur MCP ni un mécanisme de décision métier.

## 3. Broker MCP

Le broker utilise MCP `stdio` et JSON-RPC 2.0. Il est lancé localement par OpenCode et n'expose aucun port MCP réseau.
OpenCode V2 déclare le broker sous `mcp.servers.cgpt-validation` avec `type: "local"` ; les serveurs placés directement sous `mcp` sont une configuration V1 refusée.

La version source actuelle est `2.3.2` pour le broker, le contrôleur et le
superviseur, ainsi que CAB Monitor, ses modules et le moteur SGS. Le plugin utilise cette même version de base, complétée d'un
cachebuster Codex pour les installations locales. L'implémentation Python
utilise uniquement la bibliothèque standard.

Pour une demande Code Mode, la notification broker peut parvenir avant que le
wrapper natif `execute` termine. Le contrôleur corrèle l’appel `toolCalls` natif
unique et exact en cours ou terminé, avec les métadonnées complètes et un wrapper
`executed=false`. Dans un wrapper terminé, un identifiant JavaScript nu est
autorisé uniquement au champ racine `requestId` et sa valeur vient de l’input
natif observé ; toutes les autres valeurs restent littérales. La comparaison
ignore l’ordre des clés d’objets mais conserve les valeurs et l’ordre des
tableaux. Les métadonnées divergentes, les appels ou expressions additionnels,
les wrappers exécutés et les troncatures restent refusés. L’admission ne fait
qu’enregistrer la demande ; elle ne décide pas, ne répond pas `once` et
n’acquiert pas les ressources. Un accès restauré reste détenu, alors qu’un
ensemble disjoint peut avancer.

OpenCode V2 est le seul contrat natif pris en charge. Le client partagé
`cgpt-approval-bridge-opencode-client.mjs` vérifie `/api/info`, exige la
majeure 2 et authentifie toutes les requêtes HTTP et SSE en tant que `opencode`.
Le serveur reçoit son mot de passe via `OPENCODE_PASSWORD`. CAB le lit depuis
un fichier local privé, jamais depuis l'URL, un
argument, une sortie ou le modèle. Les unités reçoivent ce fichier via
`LoadCredential=opencode.password:<chemin>` et le client lit le chemin de
`CREDENTIALS_DIRECTORY`.

Un verrou exclusif `flock` garantit une instance unique pour un même espace persistant.

Après un arrêt non propre, la récupération reste synchrone avant la lecture
MCP. Sa première boucle de réparation utilise un index temporaire des couples
`(approval_id, event_type)`, construit depuis une lecture du journal et mis à
jour après chaque écriture durable réussie. Les contrôles de cohérence et
d'intégrité ainsi que les autres réparations conservent leur fonctionnement.

Les appels de liste d'approbations utilisent aussi un index temporaire local
à l'appel, construit depuis une seule lecture initiale du journal lorsque le
magasin n'est pas vide. Toutes les approbations sont réparées avant filtrage,
sans relecture du journal pour chaque recherche de présence. Les append
nécessaires conservent leurs contrôles et actualisent l'index après succès.
Le verrou du magasin, la sauvegarde des expirations avant journalisation,
le tri, le compte total, le filtre et la limite restent inchangés. Un magasin
vide n'entraîne aucune lecture du journal ; aucun cache global n'est ajouté.

La réconciliation de démarrage utilise le même index local pour sa première
boucle de réparation sous verrou du magasin. Elle ne relit plus le journal
pour chaque approbation historique, ce qui évite de bloquer la readiness sur
ces recherches répétées. Les décisions récupérées ensuite conservent leur
réparation distincte, après persistance, sans réutiliser cet index.

## 4. Persistance

### 4.1 État courant

```text
/workspace/.opencode/state/cgpt-approval-bridge/approvals.json
```

### 4.2 Journal append-only

```text
/workspace/.opencode/state/cgpt-approval-bridge/events.ndjson
```

Le journal NDJSON est durable, ordonné et chaîné par SHA-256.

Le contrôle de cohérence lit le magasin et le journal dans la même section
protégée, selon l'ordre magasin puis journal utilisé par les transitions.
Une création ou annulation concurrente ne peut ainsi devenir un faux orphelin
ou une fausse contradiction. Les compteurs de readiness proviennent du magasin
courant ; les observations du watchdog servent seulement à qualifier les
demandes encore en attente. Une vue par RUN conserve la cause d'une panne commune.

### État local et synchronisation de fichiers

Les données mutables CAB restent locales à leur instance. Une synchronisation
de fichiers peut remplacer le magasin ou le journal sans respecter les verrous
du broker, perdre des transitions et créer une branche de journal invalide.
Les sources distribuées peuvent être synchronisées ; les répertoires runtime
du broker et des contrôleurs sont exclus de cette synchronisation.

Pour Syncthing, placer les exclusions ciblées avant les éventuelles règles
d'inclusion dans le fichier `.stignore` à la racine du dossier synchronisé :
`/state/cgpt-approval-bridge` si la racine est `.opencode`, et
`/<projet>/.opencode/state/cgpt-approval-bridge` si elle contient les projets.
Préserver les autres règles et vérifier l'application effective des exclusions.
Une exclusion n'efface aucun historique. Un historique déjà divergent conserve
ses preuves et nécessite une réconciliation humaine ; aucune approbation
consommée ni permission ne peut être recréée par cette mesure préventive.

### 4.3 Checkpoint d'intégrité

Un checkpoint HMAC-SHA256 optionnel peut authentifier la tête du journal :

```text
/workspace/.opencode/state/cgpt-approval-bridge/journal.checkpoint.json
```

Les clés ne sont jamais exposées dans les interfaces de statut.

### 4.4 Durée de vie et purge d'une nouvelle session

La persistance et le journal append-only s'appliquent pendant le RUN et sa
reprise. Avant chaque nouvelle session CAB, `/CAB start` applique la procédure
`references/session-reset.md` du skill distribué : inactivité prouvée, arrêt
des ressources CAB, déconnexion native du broker, purge complète puis
reconnexion et nouveau prévol. La cohérence de l'ancien état n'est pas une
précondition de sa purge ; aucune ancienne décision n'est restaurée.

Le script distribué `cgpt-approval-bridge-reset.py` reçoit
`--confirm-new-session` et un `--state-dir` absolu par espace CAB réellement
résolu. Le broker utilise par défaut le home OpenCode et les autres composants
le workspace ; les chemins ci-dessus sont des exemples, pas une résolution
de ces emplacements. Tous les chemins personnalisés doivent être couverts.
L'outil refuse les cibles non dédiées, symboliques, imbriquées ou les verrous
occupés/non ordinaires/à liens matériels avant toute suppression. Il ne lit
aucun ancien contenu et ne suit pas les liens internes.

La purge efface également les checkpoints, anciens jobs, rappels, états de
remédiation et conflits Syncthing. Seul l'inode de `broker.instance.lock` reste
vide, verrouillé jusqu'à la fin de la purge. Un état recréé ou une erreur
interdit le démarrage. Sources, secrets, configurations, rapports et historiques
natifs des agents restent hors purge. Une reprise ne purge rien, y compris
après prévol divergent : candidate, job et preuves sont conservés selon la
section 7.

## 5. États d'approbation

```text
PENDING
APPROVED
REJECTED
NEEDS_CLARIFICATION
CANCELLED
EXPIRED
```

`PENDING` est l'état décidable. Les autres sont terminaux.

## 6. Cycle de validation

```text
OpenCode
  → request_validation pour un mandat unitaire
  → broker : validation + requestId + persistance PENDING
  → POST local vers le contrôleur
  → décision explicite Codex
  → GET /decision/<requestId> par le broker
  → corrélation + persistance + journal
  → réponse MCP corrélée vers OpenCode
  → une permission native OpenCode correspondante, consommée une fois
```

Une absence de décision ne vaut jamais approbation.

Un mandat qui attend une permission native contient l’identifiant de session,
le répertoire cible et exactement un fichier relatif pour une édition, ou une
commande complète pour Bash, système ou OpenSpec. Après une décision
`approved`, le contrôleur ne répond `once` qu’à cette permission corrélée et
consomme le mandat. Un second fichier, une seconde commande ou une seconde
permission exige un nouveau `request_validation` et une nouvelle décision
Codex.

Une opération consommée ou invalidée est écartée avant le contrôle d'admission
susceptible de modifier le registre. Le polling d'une décision historique ne
réinscrit donc pas sa session après réconciliation et ne rejoue aucune permission.

## 7. Contrôleur Codex

Le contrôleur est un programme Node.js exécuté hors sandbox. Il exige
`OC_Codex_OUTSIDE_SANDBOX=1` et un workspace de projet absolu fourni au
démarrage, lance `codex app-server`, crée un thread Codex en
lecture seule, reçoit les demandes du broker, obtient une décision structurée,
conserve les décisions pour le sondage du broker, expose une interface HTTP
locale et supervise le SSE direct OpenCode.

Codex y assume le rôle d’orchestrateur et de validateur de bout en bout : il
évalue chaque mandat, sans déléguer sa décision au broker ni à une portée de
job. L’archivage OpenSpec est traité comme un mandat distinct, approuvé
seulement après contrôle de son éligibilité, des validations et de la
cohérence finale.

`OC_CGPT_OUTSIDE_SANDBOX=1` reste un alias de compatibilité.

Au démarrage, le contrôleur restaure `controller-job.json` depuis son espace
runtime. Seule l'absence du fichier (`ENOENT`) permet un démarrage sans job.
Un JSON malformé ou une autre erreur de lecture arrête le démarrage avec un
code non nul avant l'ouverture HTTP et les interactions OpenCode ou Codex App
Server. Le diagnostic distingue JSON invalide et lecture impossible sans
reprendre le contenu, le message brut de l'erreur ou le chemin runtime.
Le fichier reste intact ; aucune réparation ou réinitialisation automatique
n'est effectuée. Les contrats valides, leurs jalons, leur gate et leurs
métadonnées de récupération conservent leur comportement de restauration.

Un JSON syntaxiquement valide est également contrôlé comme contrat : racine
objet non nulle et non tableau, identités, répertoire absolu, critères et types
persistés attendus. Une racine scalaire, un contrat incomplet ou un type
incompatible refuse le démarrage avec le diagnostic distinct « contrat
invalide ». Les champs historiques facultatifs et les extensions compatibles
restent acceptés ; le chargement ne réinitialise pas les dates, jalons, gate,
récupérations ou sessions révoquées et ne réécrit pas le fichier.

Le plugin distribue les modèles de services utilisateur
`cgpt-approval-bridge-controller.service`,
`cgpt-approval-bridge-supervisor.service` et
`cgpt-approval-bridge-monitor.service`. `/CAB start` installe ou actualise
de façon différée le contrôleur, le superviseur, le fichier d'environnement
non secret et les unités dans le profil utilisateur, exécute
`systemctl --user daemon-reload`, puis démarre explicitement les services. Il
ne les active jamais : l'installation du plugin et l'ouverture de session ne
démarrent donc aucun service CAB.

Les unités appliquent `Restart=on-failure` tant qu'elles sont en cours
d'exécution. `/CAB stop` arrête explicitement le superviseur, puis le
contrôleur, sans supprimer les unités, arrêter OpenCode ou arrêter le broker
MCP. Un RUN CAB ne doit pas les remplacer par des processus éphémères.
Le moniteur reste démarré et conserve ses connexions propres ; il ne possède
aucune dépendance systemd aux unités du contrôleur ou du superviseur. Son
arrêt nécessite une demande distincte sur son unité.


Le gate terminal contrôle également les demandes locales sans décision,
indépendamment du compteur actif et de la dernière readiness broker. En mode
manuel, le retrait d'une demande du compteur actif ne la rend pas décidée :
un ancien `pending_count: 0` ne permet pas de clôturer tant qu'elle reste
indécise. Ce contrôle ne crée ni décision ni permission.

L'interface du contrôleur écoute par défaut sur `127.0.0.1:8788`. La
configuration admet uniquement les adresses loopback `127.0.0.1` et `::1`. Ce
port n'est pas un transport MCP. Elle expose `GET /status`, `GET /job`, `POST
/job/arm`, `POST /job/progress`, `POST /job/recover`, `POST /job/disarm`, `POST
/job/terminal-gate`, `POST /broker/readiness`, `POST /validation/request`,
`POST /validation/reminder` et `GET` ou `POST /decision/<requestId>` ; les
décisions admises sont `approved`, `rejected` et `needs_clarification`.

Le contrat de job accepte `strictCommands`, booléen facultatif valant `false`
par défaut. À `true`, les permissions Bash de sa session et de son répertoire
doivent contenir exactement la commande approuvée, sans suffixe ni
instrumentation de sortie. Cette option est persistée et exposée par
`GET /job` ; le comportement existant est conservé pour les autres jobs.

La récupération explicite `POST /job/recover` remplace une session dans le
même RUN, sans utiliser `/job/arm` ni désarmer le job. Son corps porte `phase`
(`prepare`, `retry`, `reconcile` ou `complete`), `jobId`, `expectedSessionId`, `sessionId`,
`recoveryId` et `preflightRequestId`. prepare contrôle le contexte OpenCode,
MCP, l'inactivité des deux sessions et l'absence de mandat indécis ou de
permission non résolue ; il persiste le gel et invalide les autorisations
exécutables de l'ancienne session sans réécrire leurs décisions.

Pendant ce gel, seule la commande exacte `/usr/bin/true` du prévol réservé
est admise, avec décision explicite et consommation unique. complete vérifie
la décision locale et les messages natifs : réponse MCP APPROVED corrélée,
commande exit 0 puis broker_readiness READY pending_count 0. Le transfert
conserve le job, le change, les critères, le dernier jalon et strictCommands,
avec historique des récupérations et sessions révoquées, gate OPEN. Les
mutations concurrentes sont refusées pendant les contrôles et la persistance.
Un échec conserve le gel ; les sessions révoquées restent interdites après
redémarrage. Les décisions locales du prévol ne sont pas reconstruites après
redémarrage : leur absence interdit complete ordinaire et requiert une décision humaine.
La reprise humaine ciblée de complete accepte developerAuthorization et
restoredPreflightProof seulement pour le même job désarmé avec gate persistant
VALIDATED/BLOQUÉ attestant sa consommation préalable. Le préfixe des parties
natives est vérifié par empreinte canonique SHA-256 et count ; décision originale,
identités, APPROVED/reviewer CGPT, commande exacte exit 0 et READY postérieur
sont recontrôlés. tools.bash=true pendant le prévol est interdit. La décision
est restaurée comme déjà consommée après persistance du transfert ; aucun once,
Bash ou message natif n'est rejoué. Référence humaine, empreintes et gate source
restent dans recoveryHistory ; le même job est réarmé, avec gate OPEN.
prepare capture aussi une frontière count/SHA des diagnostics MCP techniques
préalables ; aucun outil natif ni approve/reject n'y est admis. Les récupérations
héritées n'excluent que les diagnostics terminés avant preparedAt et avant la
demande réservée. Les frontières et contrôles retry/reconcile restent inchangés.
Le prévol admet un polling MCP corrélé après délai de request_validation ;
la réponse APPROVED réelle, l'exécution unique et la readiness finale restent
requises. Aucune installation ni migration du broker n'est nécessaire au
correctif source.

### Retry après prévol de récupération divergent

#### Notification orpheline du prévol — correctif source non activé

Le change `fix-orphaned-validation-admission` ajoute
`POST /runs/<runId>/validation/reconcile`. Le statut du contrôleur et du RUN
expose `notificationReconciliation: rejection-only-v1` lorsque ce code est
chargé. Le manifeste de paquet seul ne prouve pas sa présence dans un processus.

Le corps comporte exactement `transactionId`, `developerAuthorization`
(référence non secrète d'un accord spécifique), `jobId`, `recoveryId` et
`approval` (notification originale). L'API cible seulement le prévol courant
d'un job armé, gate OPEN, en récupération gelée. Elle vérifie le propriétaire
durable, l'opération PREPARED, génération, manifeste, empreintes, révisions,
candidate, racine, santé, MCP, ask, absence d'accès, de décision et d'effet.
La demande native doit être terminée PENDING, suivie seulement de diagnostics
readiness ou de pollings PENDING corrélés ; le préfixe conservé par prepare
reste intact. Aucun contenu libre ne remplace ces preuves.

La réponse 201 contient un reçu REJECTION_ONLY durable sous le propriétaire
du requestId, avec transaction, job/recovery, génération, opération,
approbation, candidate, date et empreintes. L'opération porte rejectionOnly.
La validation locale reconstruite accepte seulement rejected explicite par
la route de décision normale ; approved, needs_clarification, acquisition
et once restent interdits. Aucun agent automatique n'est sollicité.
La répétition identique retourne le reçu avec HTTP 200 ; un contenu divergent
est refusé. Après perte du contexte local, le reçu seul ne restaure pas de
validation ou décision et produit notification-reconciliation-context-lost.

Après rejet explicite, le polling du même approval_id doit réellement fournir
REJECTED. Le retry décrit ci-dessous reste inchangé : nouvel identifiant de
prévol et d'approbation, même candidate, même RUN/job/recovery, frontières et
critères conservés, puis nouveau prévol complet avant complete.

L'admission ordinaire contrôle ask avant l'enregistrement durable commun du
propriétaire et de l'opération. Une erreur de persistance ferme le registre
sans lancer la validation ni transmettre une permission. Une notification
ancienne dont le contexte manque exige toujours une réconciliation explicite.

Le reçu et rejectionOnly sont des extensions conservatrices du registre 4 :
un ancien lecteur strict peut les refuser. Après première utilisation, aucun
retour aux anciens modules ni restauration d'une sauvegarde runtime antérieure
ne doit effacer ces preuves. L'installation et le chargement restent distincts
de ce lot source. L'update forcé 2.1.6 ne consulte pas l'état de récupération
pour décider de remplacer les fichiers ou redémarrer systemd ; le profil
frozen-recovery-controller conserve ses contrôles spécifiques lorsqu'il est
explicitement sélectionné.

#### Réconciliation explicite du rejet après redémarrage — préparation 2.1.7

La phase `reconcile-rejected` conserve le RUN/job et la candidate. Elle exige
`developerAuthorization`, les identités recovery, `previousPreflightRequestId`,
un `preflightRequestId` inédit et `rejectedPreflightProof` (nombre de parties
outils et SHA-256 JSON canonique). Elle relit l'historique et scelle uniquement
un rejet terminal sans effet. Les erreurs request_validation MCP -32602 sont
admises seulement avant l'unique soumission enregistrée avec les mêmes
identifiants et `/usr/bin/true` exact. Aucun autre outil ou effet n'est admis.
Le reçu conserve l'autorité et l'empreinte ; aucune décision locale n'est
reconstruite. Un nouveau prévol reste obligatoire. Ce travail source ne
prouve pas son installation réelle.

#### Retry ordinaire préservé

Après refus sans effet, conserver la candidate, le job et le runtime. Aucun
renouvellement de session, abandon technique ni purge n'est autorisé par cet
incident. POST /job/recover accepte phase retry avec jobId, expectedSessionId,
sessionId candidate et recoveryId inchangés, previousPreflightRequestId égal
à la réservation courante et preflightRequestId inédit. Les préconditions de
contexte, santé, MCP, inactivité et absence de permissions ou demandes non
résolues restent obligatoires.

Le contrôleur exige un refus natif REJECTED corrélé à une décision locale
rejected non consommée, ou une erreur native MCP -32602 avant enregistrement.
Un délai seul, une erreur générique, une décision approved, une commande ou
un autre outil natif interdit retry. Le polling ordinaire conserve approval_id.

retry persiste les identifiants antérieurs et une empreinte SHA-256 du préfixe
des parties tool natives, sans contenu de message. retry et complete vérifient
ce préfixe ; seules les nouvelles preuves après cette frontière composent le
nouveau prévol. Un historique altéré ou perdu conserve le gel. Les anciennes
requêtes et approbations ne sont pas réutilisables ; décisions, critères,
jalons et strictCommands restent intacts. Le superviseur attend complete.

Le nouveau prévol exige /usr/bin/true exact avec le change attendu, décision
explicite, réponse MCP corrélée, permission once, exit 0 puis READY sans demande
ni permission parasite. complete conserve la candidate et le job. Un nouvel
écart sûr autorise seulement un nouveau retry explicite dans cette même
candidate, sans concurrence ni rejeu du travail prouvé. Le checkpoint métier
conserve les tentatives et leurs références natives. Une preuve locale perdue
après redémarrage n'est pas recréée implicitement. OpenCode reste ouvert.

Depuis CAB 1.0.2, retry accepte aussi le REJECTED obtenu par poll_approval ou
get_approval après timeout de request_validation, pour la même approbation,
avec décision locale rejected non consommée et identités/opération exactes.
Un timeout seul ou PENDING seul reste insuffisant ; chaque demande enregistrée
doit avoir un refus terminal. Un arrêt ciblé explicitement demandé par le
développeur reste distinct de retry : gate BLOQUÉ et réconciliation avant
désarmement et libération, sans purge ni interruption des autres RUN.

### Limite de réconciliation des prévols OpenCode V1

Les versions CAB précédentes pouvaient reconstruire un prévol exécuté sans
permission `once` en s'appuyant sur `tools.bash=true` dans le message utilisateur
V1 et sur une autorisation humaine spécifique. OpenCode V2 ne prend pas en charge
ce champ dans le corps des prompts ni dans le schéma documenté des messages
utilisateur. CAB 2.1.6 refuse cette ancienne phase `reconcile` avec
`preflight-native-allow-not-proved`, conserve le job et n'infère aucune
autorisation ni exécution. Un autre échec de preuve ne consomme aucune permission.

Les nouveaux prévols V2 contrôlent les règles natives `permissions`, exigent
`ask` pour les opérations concernées et requièrent une décision CAB corrélée
ainsi qu'une permission `once` propre avant l'effet natif. Les métadonnées V2
arbitraires ne remplacent jamais la preuve `tools` désormais absente.

### Garde des permissions natives — CAB 1.0.1

Pour un job armé, l'admission d'une validation exécutable, l'enregistrement
d'une décision `approved` manuelle ou automatique et la transmission native
de `once` vérifient par HTTP la session, son répertoire et ses règles. La
dernière règle couvrant le type `bash` ou `edit` doit avoir pattern `*` et
action `ask`, y compris lorsqu'un nom de permission contient des jokers.
Une règle spécifique en dernière position est refusée de façon conservatrice.
La candidate est également contrôlée pendant prepare, retry, reconcile et
complete. Une transition ou décision concurrente est recontrôlée après
chaque attente avant mutation ; un refus explicite reste possible sous allow.

Les diagnostics sont `native-permission-ask-required`,
`native-permission-control-unavailable`, `native-permission-context-divergent`
et `preflight-native-ask-required` pour la candidate. Le contrôle HTTP est
borné à dix secondes. Il n'écrit pas de permission, ne consomme pas de mandat
en cas d'échec et préserve les usages historiques sans job armé.
La réactivation suit `noReply`, PATCH `ask`, lecture native puis génération
sans nouveau champ `tools`. CAB ne peut rendre une modification externe des
règles atomique avec l'exécution native ; leur stabilité reste requise.

Le superviseur écoute par défaut sur `127.0.0.1:8789`. Il conserve son état
dans `.opencode/state/cgpt-approval-bridge/`, observe le contrat de job et la
session OpenCode, puis adresse une reprise à la même session après 60 secondes
par défaut si le gate terminal est ouvert. Il ne crée ni session de
remplacement, ni mandat, ni décision CAB. Lorsqu’une récupération est préparée,
il suspend les relances ; après complete, il suit la session transférée.

L'activité SSE est corrélée au job, à sa session et au répertoire lorsqu'il
est fourni par l'événement. Les événements d'autres sessions ou répertoires,
les heartbeats de transport et les trames sans identité exploitable ne
repoussent pas la reprise. Un JSON SSE invalide reste observable sans contenu
brut dans `lastEventError`, sans actualiser l'activité. Un changement de job,
session ou répertoire invalide l'ancienne horloge ; les états déjà enregistrés
restent lisibles sans migration. Le gel de récupération reste prioritaire.

Après un événement SSE terminal, le contrôleur relit le transcript natif
uniquement lorsqu'une opération de cette session reste `ISSUING`, `EXECUTING`
ou `UNKNOWN`. Il applique les mêmes contrôles de session, permission, callID,
cible et temps que pour une partie SSE directe. Une partie prouvée clôt
l'opération même avec un code de sortie non nul ; elle ne vaut pas succès de
prévol. Si la relecture est indisponible ou ne fournit aucune preuve exacte,
la protection reste détenue.

Le statut public du superviseur expose `lastProvenMilestone` et `terminalGate`
depuis le dernier contrat observé ; ils sont indisponibles sans job armé.
`lastReconciliationAt` et la cause courante distinguent une observation passée
d'une réconciliation échouée. `resumeAttemptCount` compte les émissions de
reprise du job, séparément du résultat de `lastResumeAttempt`. L'incrément
est persisté avant émission ; un échec de cette persistance interdit la
requête et publie `resume-persistence-failed`. Un refus ou une préparation
abandonnée avant émission ne compte pas, contrairement à un échec réseau
après émission. Le compteur est conservé au redémarrage et lors du transfert
de session du même job ; un autre job commence à zéro. Un ancien état sans
compteur publie `null` tant que ce job reste surveillé, sans reconstruction
de son historique. Aucun paramètre de configuration supplémentaire n'est requis.

## 8. Supervision OpenCode

```text
OpenCode : http://127.0.0.1:4096
Health   : GET /api/info
MCP      : GET /api/mcp
Sessions : /api/session
Messages : /api/session/{id}/message
Permissions : /api/permission/request et /api/session/{id}/permission/{requestID}/reply
SSE      : GET /api/event
```

Les réponses de permission natives doivent porter `x-opencode-directory` avec
la location exacte de la session et de la permission ciblée. La location par
défaut du client ne peut pas remplacer ce scope lorsque plusieurs locations
OpenCode sont utilisées.

Après reconnexion ou divergence, le contrôleur réconcilie l'état via HTTP et consulte les permissions OpenCode.

L'état authentifié `GET /api/mcp`, dans la location cible, est l'autorité de
connexion du broker pour les sessions persistantes. Si `cgpt-validation`
n'est pas `connected`, CAB peut appeler les routes V2 ciblées de connexion ou
déconnexion MCP et relire l'état. CAB n'appelle aucune route V1 ni
`/instance/dispose` et ne termine ni ne démarre directement le broker, qui
est détenu par OpenCode.

Après la purge d'un nouveau RUN et ce contrôle, CAB crée une nouvelle session
maîtresse persistante par `POST /api/session` ; seule une reprise du même RUN
réutilise sa session, sauf remplacement explicitement vérifié par /job/recover. CAB transmet les mandats uniquement par
`POST /api/session/<id>/prompt`. Le test de bout en bout et le travail ultérieur
restent dans cette session visible du développeur.

### Cadences de la boucle de pilotage

Le suivi consomme les événements SSE en temps réel, avec curseur durable et
attente HTTP de décision bornée ; un repli technique progressif couvre la perte
du flux. Aucun tour LLM de polling à cadence fixe n'est imposé. La collecte
statistique native conserve sa couverture et N/A pour les mesures absentes ;
les sondes initiale/finale restent vérifiables sans réveils LLM périodiques.

La fraîcheur de huit heures est vérifiée au seul démarrage initial d'une session
PLLM automatique. Le choix du RUN parent reste conservé pendant les tâches,
sous-jobs, pauses et reprises ; le seul vieillissement du rapport ne relance
aucune évaluation. Une panne réelle du modèle ou une instruction explicite peut
faire réévaluer le choix par l'orchestrateur parent, avec prévol et réconciliation.
Sans politique admissible, conserver preuves et état puis attendre l'instruction
du développeur, sans benchmark ni réessai automatique. Une erreur de test métier
ou de CAB seule ne constitue pas une panne du modèle.

La collecte native remplace les tours LLM périodiques. Les mesures ne déclenchent
aucune évaluation fournisseur ; conserver leur couverture et leurs lacunes.

Ces obligations appartiennent au protocole de l'orchestrateur distribué dans
la commande et les skills. Elles n'ajoutent pas un ordonnanceur autonome de
benchmark PLLM au broker, au contrôleur ou au superviseur.

## 9. Readiness et healthcheck

### Compactage coordonné des contextes

Le compactage dépend de la pression native du contexte ou d'une demande
explicite, à une frontière sûre après checkpoint. Aucun calendrier fixe n'est
imposé. Une réussite conjointe exige deux preuves natives de fin ; une API
absente avec contexte intact ne bloque pas à elle seule le RUN. Ne pas rejouer
un compactage d'effet inconnu et vérifier la continuité avant reprise.

OpenCode expose `POST /api/session/<id>/compact`. Codex App Server expose
`thread/compact/start` sur la connexion qui possède la session active : sa
réponse immédiate est seulement un accusé de lancement ; la fin doit être
observée via l'item natif `contextCompaction` achevé, corrélé au bon thread.
Le thread auxiliaire de décision créé par le contrôleur ne remplace pas celui
de l'orchestrateur principal. Une API non exposée doit rester une limite
signalée, pas une preuve fabriquée. OpenCode V2 ne fournit pas de route `/instance/dispose` dans le contrat utilisé.
Le compactage s'effectue par `POST /api/session/<id>/compact`, et son achèvement
reste vérifié par les événements ou messages natifs V2.

Cette règle décrit le pilotage attendu ; elle ne prétend pas qu'un automate
de compactage conjoint est déjà implémenté dans le contrôleur.

`broker_readiness` expose `READY`, `DEGRADED`, `BLOCKED` ou `HUMAN_REQUIRED`, avec cause racine, action recommandée, disponibilité du contrôleur, compteurs d'approbations et disponibilité éventuelle d'une auto-récupération.

Le broker publie périodiquement cette readiness au contrôleur local.

Lorsqu'un mandat notifié reste PENDING sans décision, le broker adresse aussi
au contrôleur une relance corrélée toutes les trente secondes. En mode
manuel, le contrôleur signale le rappel dans son statut sans créer de thread
ni de tour Codex ; seul l'orchestrateur principal publie la décision HTTP.
La même garde protège les heartbeats de relance. En mode automatique, le
contrôleur conserve la transmission à sa tâche orchestratrice, le heartbeat
de reprise et la notification locale persistante en cas d'indisponibilité.
Cette relance ne constitue jamais une décision ni une permission OpenCode.

Le healthcheck vérifie la santé OpenCode, le contrôleur, le superviseur, Codex
App Server, le SSE OpenCode et la fraîcheur de `broker_readiness`. Un état
fonctionnel `BLOCKED` ou `HUMAN_REQUIRED` n'entraîne pas un redémarrage
aveugle des services CAB.

## 10. Watchdogs et diagnostic

CAB sépare le watchdog des approbations `PENDING` et le watchdog de progression globale. Ce dernier distingue activité MCP, activité du contrôleur et progression métier réelle.

CAB synthétise une `root_cause` et une `recommended_action` couvrant notamment magasin, journal, intégrité, cohérence, workers, contrôleur, notifications, décisions, réconciliation et progression de session.

## 11. Remédiation contrôlée

Classes : `OBSERVE`, `DIAGNOSTIC`, `CONTROLLED`, `MANUAL`.

Les remédiations `CONTROLLED` utilisent préconditions, budget de tentatives, cooldown, idempotence, condition de succès, conditions d'abandon et escalade vers `HUMAN_REQUIRED`.

Actions actuellement exécutables :

```text
RECOVER_NOTIFICATION_LEASE
RECONCILE_PENDING_APPROVALS
RETRY_RECONCILIATION
REPAIR_CONSISTENCY
```

## 12. Auto-remédiation

L'auto-remédiation est désactivée par défaut et fonctionne en `default deny`. L'ordonnanceur automatique est actuellement limité à `RECOVER_NOTIFICATION_LEASE`.

Il est protégé par un circuit breaker persistant : `CLOSED`, `OPEN`, `HALF_OPEN`.

## 13. Reprise après crash

CAB détecte un arrêt non propre et peut, lorsque l'état est non ambigu, libérer des leases techniques abandonnées, traiter des tentatives orphelines, rechercher une décision déjà disponible, reprendre une notification ou réparer une divergence sûre.

Une divergence ambiguë conduit à `HUMAN_REQUIRED`.

## 14. Variables de configuration du broker

### Persistance et journal

- `CGPT_APPROVAL_STORE`
- `CGPT_APPROVAL_JOURNAL`
- `CGPT_BROKER_INSTANCE_LOCK`
- `CGPT_JOURNAL_HMAC_KEY`
- `CGPT_JOURNAL_HMAC_KEY_ID`
- `CGPT_JOURNAL_HMAC_PREVIOUS_KEYS`
- `CGPT_JOURNAL_CHECKPOINT_PATH`

### Contrôleur

- `CGPT_CONTROLLER_URL`

### Watchdogs

- `CGPT_PENDING_WATCHDOG_INTERVAL`
- `CGPT_PENDING_WATCHDOG_WARNING`
- `CGPT_PENDING_WATCHDOG_STALLED`
- `CGPT_SESSION_WATCHDOG_INTERVAL`
- `CGPT_SESSION_WATCHDOG_WARNING`
- `CGPT_SESSION_WATCHDOG_STALLED`

### Remédiation

- `CGPT_REMEDIATION_ORPHAN_TIMEOUT`
- `CGPT_AUTO_REMEDIATION_ENABLE`
- `CGPT_AUTO_REMEDIATION_ACTIONS`
- `CGPT_AUTO_REMEDIATION_INTERVAL`
- `CGPT_AUTO_REMEDIATION_CB_FAILURE_THRESHOLD`
- `CGPT_AUTO_REMEDIATION_CB_FAILURE_WINDOW`
- `CGPT_AUTO_REMEDIATION_CB_OPEN_SECONDS`
- `CGPT_AUTO_REMEDIATION_CB_STATE_PATH`

## 15. Variables du contrôleur et du healthcheck

- `OC_Codex_WORKSPACE` : racine absolue du projet à piloter ; aucune liste de
  projets n'est codée dans CAB
- `OC_Codex_OUTSIDE_SANDBOX`
- `OC_Codex_OPENCODE_URL`
- `OC_Codex_STATUS_HOST` : `127.0.0.1` ou `::1` uniquement
- `OC_Codex_STATUS_PORT`
- `OC_Codex_RECONNECT_MS`
- `OC_Codex_MAX_COMMAND_LENGTH` : limite inclusive de commande, 16 384 unités
  UTF-16 par défaut (`String.length` JavaScript). L'alias
  `OC_CGPT_MAX_COMMAND_LENGTH` est utilisé seulement si le nom principal est
  absent. Une valeur fournie doit contenir uniquement des chiffres ASCII et
  représenter un entier strictement positif sûr JavaScript ; une valeur vide
  ou invalide arrête le démarrage avant HTTP et modification du registre.
  Configurer `2000` rétablit le seuil précédent. La limite est commune aux
  contextes et aux demandes/rappels historiques, resource et par RUN.
  Un dépassement retourne HTTP 400 JSON (`command-too-long`, `message`,
  `maxLength`, `actualLength`, `unit: utf16`) avant tout enregistrement
  d'opération ou de validation. Le diagnostic ne contient pas la commande ;
  le broker en conserve les seules longueurs validées dans sa trace d'échec
  de notification, sans créer de décision. Commande exacte, décision corrélée
  et permission native `once` unique restent exigées selon les règles existantes.
  La limite du corps HTTP (256 KiB) reste indépendante, même si la limite de
  commande configurée est supérieure.
- `OC_Codex_DECISION_MODE` : `manual` par défaut ou `automatic` pour
  utiliser le chemin de décision existant via Codex App Server ; en mode
  manuel, les demandes restent PENDING jusqu'à une décision HTTP explicite,
  et les rappels ne lancent aucun thread ni tour Codex auxiliaire
- `OC_Codex_CONTROLLER_URL` : URL commune au healthcheck et au superviseur ;
  accepte la base HTTP du contrôleur ou son endpoint `/status`, avec slash
  final éventuel. Les deux clients résolvent `/status` une seule fois ; le
  superviseur retrouve la base pour `/job`
- `OC_Codex_SUPERVISOR_URL`
- `OC_Codex_SUPERVISOR_STATUS_HOST` : `127.0.0.1` ou `::1` uniquement
- `OC_Codex_SUPERVISOR_STATUS_PORT`
- `OC_Codex_SUPERVISOR_RESUME_DELAY_MS` : 60 secondes par défaut
- `OC_Codex_SUPERVISOR_POLL_INTERVAL_MS`
- `OC_Codex_SUPERVISOR_STATE_PATH`
- `OC_Codex_READINESS_MAX_AGE_MS`
- `CODEX_COMMAND`

Les variables historiques équivalentes préfixées `OC_CGPT_` restent admises
par le contrôleur et le healthcheck pour préserver les installations existantes.

## 16. Commande `/CAB`

Le jeu de commandes comprend uniquement `CAB.md` (procédure canonique) et
`CABU.md` (argument fixe `update`, aucun argument supplémentaire admis). CABU
vérifie le fichier frère et sa version avant effet. Leur présence dans les
sources ne prouve pas un enregistrement natif ou une installation dans un
profil Codex. `cab.md` et `/cab` sont retirés.


La commande Codex `/CAB`, définie dans `.codex/commands/CAB.md`, orchestre le
cycle de vie des ressources de communication CAB. Elle ne remplace pas le
broker, ne rend pas de décision d'approbation et ne modifie pas le projet
piloté.

- `/CAB status` et `/CAB status --run <run_id>` consultent les vues GET CAB,
  les états natifs accessibles et les checkpoints/tâches ciblés. Le tableau
  indique explicitement activité, attente du pair nommé et sa cause, attente
  interne, arrêt, clôture ou statut indéterminé. Une ancienne attente levée ne
  prime pas sur une reprise prouvée ; codeur idle et orchestrateur actif sont
  distincts. La réponse se termine après le rapport, sans boucle de pilotage,
  message, écriture ni opération de cycle de vie. La commande distribuée
  définit le format exact et les règles de collecte ;
- `/CAB start` purge les seuls anciens états CAB après contrôle d'inactivité,
  vérifie `/api/mcp`, initialise la supervision et crée une nouvelle session
  maîtresse ; la reprise conserve son état, y compris après prévol divergent
  dans la candidate selon la section 7 ;
- `/CAB run` arme un contrat de job durable et actualise ses jalons avant de
  transmettre les mandats ; le superviseur reprend cette même session tant que
  le gate terminal reste ouvert ;
- `/CAB test` réalise un test non destructif du chemin de validation complet
  dans cette même session ;
- `/CAB update` prépare à chaud puis bascule les seuls composants modifiés,
  avec transfert compatible ou repli protégé et bilan des versions réelles.
- `/CAB stop` retire uniquement les ressources CAB qu'elle a créées. Elle ne
  doit ni arrêter directement le broker géré par OpenCode ni fermer
  arbitrairement OpenCode.

## 17. Statistiques à l'archivage

Le protocole charge le skill embarqué `coding-session-statistics` dès le début
de chaque change. Après chaque archivage autorisé et réussi, l'orchestrateur
fait générer `openspec/changes/archive/<archive>/STATISTICS.md` sous un mandat
d'édition distinct. Le relevé de quota final et la fin de l'intervalle suivent
l'archivage et précèdent la synthèse. Un lot exige un rapport par archive.

La preuve du rapport (existence, six sections, UTF-8/LF et totaux cohérents)
est un critère de fin du job avant toute clôture normale `TERMINÉ`. Le
contrôle est assuré par l'orchestrateur ; le gate HTTP existant ne lit pas
le projet. Si la publication échoue, le cycle reste incomplet et seul le
rapport est repris, sans réarchivage. Les mesures absentes restent `N/A`
motivées. Le contrôleur peut fournir un brouillon déterministe depuis ses
agrégats filtrés ; seul l'orchestrateur vérifie et fait publier le rapport.
Le service n'écrit jamais dans l'archive et ne décide aucune approbation.

Le profil optimisé prépare les agrégats pendant le travail. Après publication
et archive prouvées, la phase /closing limite la réservation au rapport et
libère les ressources métier. Le rapport et le gate restent obligatoires avant
livraison ; une nouvelle référence ne défait pas cette publication figée.

### Statistiques natives, fenêtres et coordination 1.10.7

SessionStatistics conserve ses agrégats et son brouillon individuel à six sections. Son snapshot schéma 2 lit le schéma 1 ; les métriques de ressources portent leur borne availableFrom sans reconstruction rétroactive. ObservationStatistics conserve séparément, dans son magasin schéma 2 lié au projet exact, segments, événements et imports filtrés dans controller-observations.json privé. Les sources se recouvrant ne sont pas additionnées ; busy et issuedEffectMs ne prouvent pas du codage productif.

GET /statistics/view et /runs/<runId>/statistics/view acceptent selection=current|last|24h|7d|30d, runId/contextId et format=markdown. La dernière livraison exige un passage DELIVERED observé, pas une publication ou une lecture. POST /statistics/import reçoit seulement {bundle}, limité à 64 MiB, pour le projet exact ; l'import est durable, idempotent et neutre sur les décisions, permissions et réservations. Les données natives gardent au plus 30 jours et 200000 éléments par famille ; l'absence de couverture reste INCONNU.

cgpt-approval-bridge-import-observations.mjs lit uniquement les chemins explicites --samples, --config, --monitor, --quota et --proof ; il produit --output sans écraser un fichier existant. --samples est répétable pour des journaux successifs ordonnés, jusqu'à 32 fichiers. L'audit doit déclarer l'arrêt de son collecteur. La lecture JSONL est progressive, limitée à 512 MiB par fichier et 2 MiB par ligne, avec contrôle de stabilité, fichiers ordinaires et refus des liens. Aucun chemin présent dans le contenu n'est suivi. Les quotas restent partagés ; une différence exige même compte, fenêtre et reset.

La référence concurrent-runs.md détaille accès, révisions, publication, supervision et gel exceptionnel. Le contrôleur distribué utilise ResourceRunRegistry ; le lecteur RunRegistry historique conserve la qualification des anciens formats et ne fournit plus une barrière métier dans le profil courant.

## 18. Secrets

Les clés HMAC et autres secrets doivent être injectés par l'environnement et rester hors Git, des journaux, des diagnostics et des sorties utilisateur.

## Contextes concurrents 1.10.7

Le registre controller-runs.json schéma 4 persiste sous autorité flock les identités, portées, accès actifs, files incompatibles, opérations, révisions, reçus et exceptions. Les schémas 1/2/3 sont restaurés en mode migration requise, sans nouvelle permission. Le magasin d'approbations broker conserve son schéma extensible 2 ; les champs d'opération nouveaux sont persistés/corrélés et la capacité resource-scoped-v1 empêche un jeu mixte d'autoriser un effet.

POST /runs/reserve attribue change/intention ; resources déclare la portée et exclusiveResources demande l'optimisation privée vérifiée. /extend et /resources changent la génération à une frontière sûre. GET /runs/<runId>/locks expose révisions et accès du RUN. GET /runs/<runId>/operations expose en lecture seule une projection filtrée des opérations durables, dont onceAcknowledged, sans bearer token, chemin, commande ou contenu natif. Une valeur false signifie seulement qu’aucun accusé durable n’a été enregistré ; elle ne prouve pas l’absence d’effet. /locks/acquire attribue un ensemble complet ou WAITING sans verrou partiel. /locks/attach rattache une correction approuvée dans le même ensemble ; aucune extension de ressources n'attend en détention.

La projection opérations est limitée au RUN du chemin et à 200 entrées ;
`operationId` permet un filtre exact. Elle fournit état, callID, permissionId,
`onceAcknowledged`, décision sûre, preuve de reprise d’une permission pendante
et état d’accès, mais jamais le bearer token, le contenu ou la cible.
`onceAcknowledged` décrit l’accusé durable du contrôleur ; un `false` ou nul ne
prouve pas l’absence d’effet. Il doit être croisé aux GET natifs de
permission/historique.

Après redémarrage, une décision est restaurée uniquement depuis une demande
native terminée et une réponse `APPROVED` exacte, avec identités et empreintes
concordantes. CAB ne continue le même `once` que si deux lectures natives
stables confirment la permissionId et le callID exacts toujours pendants, un
outil unique `running` avec `executed=false`, et les révisions et accès valides.
Une réponse acquittée, une permission absente, un outil commencé, un historique
incomplet ou une identité divergente interdit tout nouvel envoi. Une issue
inconnue reste protégée jusqu’à une fin native corrélée ; aucun timeout ni idle
ne prouve `NO_EFFECT`. L’incertitude conserve uniquement les ressources
recouvrantes, et un RUN indépendant peut progresser sans gel global.

Lors d'une nouvelle réservation, une suspension propre au RUN ne s'applique que si sa réservation précédente est encore RESERVED. Après libération réconciliée en ABANDONED ou DELIVERED, le même propriétaire peut obtenir une génération et un contexte neufs ; le STOP précédent reste dans l'historique sans être hérité. Les contrôles globaux restent systématiques, ainsi que ceux de propriétaire, de change déjà livré, de dépendances et de ressources. Cette transition ne transmet ni décision consommée ni permission native et ne modifie pas le schéma du registre.

Les notifications concurrentes du broker utilisent /validation/resource-request et /validation/resource-reminder, absentes des anciens contrôleurs. Les routes historiques restent disponibles sur le contrôleur 1.10.7 sous les mêmes gardes ; aucun repli vers leur chemin ancien ne transporte un RUN vers un ancien contrôleur. Les modules chargés vérifient leurs versions cohérentes avant démarrage.

Chaque request_validation ajoute coordination_protocol, operation_id, operation_digest, expected_revisions et access_id optionnel, en plus de run_id, reservation_version et resources. La décision reprend ces identités et le manifeste. Le contenu est préparé hors détention d'écriture inutile ; avant once, le contrôleur recontrôle les accès, révisions, session et règles natives ask. Un jeton restauré ou libéré ne donne pas une nouvelle permission. /locks/reconcile exige la frontière native prouvée et renouvelle token/fencing sans relâcher les fichiers ; une correction utilise une identité neuve.

Après `/locks/release` ou une publication, le contrôleur retire le jeton brut
de l'accès avant persistance et réponse. Le rejeu exact reste idempotent par
`releaseDigest`, empreinte de la requête complète ; un accès `RELEASED` ne
réexpose pas la capacité bearer.

Le démarrage de l'appel MCP ne prouve pas encore l'admission de sa notification.
Avant une décision, vérifier la corrélation native et l'enregistrement du
propriétaire de la demande dans le contrôleur. Une notification non admise ne
devient pas approuvable parce que le broker est READY. Son diagnostic reste
distinct d'une divergence du magasin et du journal.

Les révisions sont calculées par chevauchement des ressources : un fichier
peut hériter d'une modification de son répertoire et réciproquement.
`GET /runs/<runId>/locks` expose les révisions des clés réservées ; l'absence
d'une clé feuille dans cette réponse ne signifie donc pas révision zéro.
Déclarer les clés fines nécessaires avant le relevé, ou résoudre leur révision
depuis le snapshot du registre selon le même chevauchement, puis soumettre le
manifeste exact. Une révision refusée exige un diagnostic et un nouveau manifeste
après annulation prouvée de la demande sans effet, sans recycler une approbation.

La fin native est corrélée par session, type, empreinte de cible, callID disponible et dates. Le registre conserve séparément l'état terminal technique et l'issue native `completed`/`error`. `/locks/release` persiste effets connus, révisions et libération avec `COMPLETED`, `NO_EFFECT` ou `RECONCILED`. Pour une écriture, `NO_EFFECT` exige une erreur native `edit` corrélée, une preuve relue du transcript et des révisions inchangées ; une réussite, une commande en erreur ou une preuve inconnue ne permet pas cette issue. Une fin inconnue garde sa protection et bloque le gate normal. Une correction a son mandat et once propres. Les alias physiques de fichiers sont refusés et les révisions de sous-arbre remarquent les créations.

Pour une notification `request_validation` qui suit une erreur MCP CodeMode, le contrôleur accepte uniquement la partie native normalisée marquée `nativeMcpError` dont l'identité complète concorde avec le payload reçu. Cette vérification ne transforme pas l'erreur en décision et ne rejoue aucune permission. Une demande terminale `NOT_ADMITTED` ne peut pas être rouverte avec le même identifiant.

POST /runs/<runId>/publish vérifie toutes les écritures à publier, protections et proofRevisions puis persiste un reçu idempotent, séquence de publication, génération et éventuel REPORT. referenceVersion reste un ordre observable sans invalider automatiquement les pairs. /reconcile porte expectedRevisions et evidence pour les seules ressources affectées. Les anciennes /integration et /integration-request sont refusées ; /integration-status conserve une consultation ciblée sans lecture de cohorte.

POST /runs/<runId>/suspend reçoit PAUSE, STOP ou RESUME avec version/evidence. /coordination/global/request n'admet que GLOBAL_RECONCILIATION, SHARED_MAINTENANCE, GLOBAL_PAUSE ou GLOBAL_STOP, scope=all et référence d'autorité. /confirm vérifie la cohorte native avant HELD ; /release exige les preuves et une reprise explicite. Une défaillance commune de magasin/journal peut fermer conservatoirement l'admission pour réconciliation, sans réparer ni purger. Le superviseur distingue attentes légitimes et reprend seulement après recontrôle ; le healthcheck reste diagnostique.

/coordination/migrate est réservé à une maintenance autorisée et quiescente. Une sauvegarde privée synchronisée précède la conversion ; les identités, demandes consommées, historiques et reçus restent conservés. Les RUN restent en PAUSE et maintenancePreflightRequired interdit le métier jusqu’à un prévol exact /usr/bin/true en read, once acquittée, exit 0 et accès libéré, après levée explicite du gel pour le seul RUN cible. /coordination/rollback avant nouvel usage restaure la sauvegarde exacte sous quiescence. Après nouvelles opérations ou effets, une réconciliation/conversion explicite est requise ; aucun état récent n'est effacé. Les procédures détaillées et exemples sont dans la référence distribuée. Aucune variable d'environnement nouvelle n'est requise.

Les usages historiques uniques sans RUN restent compatibles, mais leurs sessions/racines mutables sont enregistrées dans legacySources. Aucune réservation Multi-RUN ne les dépasse. /coordination/legacy/reconcile n'efface cette trace qu'après clôture historique, quiescence native et preuves examinées sous HELD pour réconciliation/maintenance ; legacyHandoffs conserve le reçu. Cette transition exceptionnelle ne réintroduit pas de barrière ordinaire entre RUN coordonnés.


## CAB Monitor — supervision web 1.10.7

Le serveur indépendant `cgpt-approval-bridge-monitor.mjs` utilise uniquement
Node.js et les ressources locales de `web-monitor/`. Il n'appelle aucun LLM.
Il partage une collecte entre tous les navigateurs et conserve les dernières
observations connues pendant une panne, en les marquant anciennes.

| Variable | Défaut | Contrat |
| --- | --- | --- |
| `OC_Codex_WORKSPACE` | obligatoire | Racine absolue du projet observé. |
| `OC_Codex_MONITOR_HOST` | `127.0.0.1` | Seulement `127.0.0.1` ou `::1`. |
| `OC_Codex_MONITOR_PORT` | `8790` | Entier de 1024 à 65535. |
| `OC_Codex_MONITOR_POLL_INTERVAL_MS` | `1000` | Collecte de 250 à 60000 ms, sans chevauchement. |
| `OC_Codex_MONITOR_STALE_MS` | `10000` | Fraîcheur de 1000 à 300000 ms. |
| `OC_Codex_MONITOR_TIMEOUT_MS` | `2000` | Timeout de collecte de 100 à 10000 ms. |
| `OC_Codex_CONTROLLER_URL` | `http://127.0.0.1:8788` | Base HTTP loopback ou endpoint `/status`. |
| `OC_Codex_SUPERVISOR_URL` | `http://127.0.0.1:8789` | Base HTTP loopback ou endpoint `/status`. |
| `OC_Codex_OPENCODE_URL` | `http://127.0.0.1:4096` | Base HTTP loopback. |

Chaque variable accepte l'alias `OC_CGPT_` si son nom principal est absent.
Les URLs refusent identifiants, redirections, requêtes et chemins arbitraires.
La configuration invalide refuse le démarrage avant collecte. Les adresses
loopback `127.0.0.1`, `::1` et `localhost` sont admises comme sources.

Le moniteur fournit `GET /`, `/app.mjs`, `/stats.mjs`, `/style.css`, `/api/identity`,
`/api/snapshot` et `/api/events`. `/api/identity` retourne uniquement sa version
et le workspace canonique pour le bootstrap sans transmettre les vues multi-RUN.
`/api/snapshot` reste la vue complète du tableau de bord ; `/api/events` diffuse
un snapshot initial puis les vues actuelles
par SSE. La reconnexion reçoit une vue complète. Les autres méthodes sont
refusées sauf les POST fermés de maintenance statistique et de gestion décrits ci-dessous ; aucun proxy générique, bouton d'approbation ou accès au runtime
privé n'est proposé. Les vues sont servies sans cache, avec CSP locale et
contrôle de l'origine. Les clients lents sont déconnectés ; au plus vingt
clients SSE simultanés sont admis par serveur.

Le contrôleur fournit `GET /monitor/events`, en JSON ou SSE si l'en-tête
`Accept` vaut `text/event-stream`. Son journal en mémoire retient au plus
500 transitions, avec identité de démarrage, séquence, horodatage et
identifiants corrélés admis. Les décisions et états natifs utilisent des enums fermés. Les changements
d’état d’opération sont corrélés ; le bruit des trames SSE brutes est exclu. Corps,
commandes, sorties, raisons libres et données d'environnement sont exclus.
Cette route reste diagnostique et ne passe pas par le sondage de décision.
Le moniteur reçoit les événements immédiatement et réconcilie les statuts
avec une diffusion regroupée sous 50 ms et réconcilie ensuite les statuts ;
la collecte périodique sert de repli. Une connexion de source sans en-tête
expire selon le timeout configuré ; un flux muet est reconnecté après 30 s.
Il retient 200 transitions et la page montre les 50 dernières après filtrage.
Un redémarrage ou une troncature rend la couverture partielle visible.

Les statuts historiques, globaux et par RUN portent
`configuration.maxCommandLength` et `configuration.commandLengthUnit`.
La valeur résolue par le contrôleur est affichée en UTF-16 ; 16 384 reste
le défaut documenté, jamais une valeur de remplacement pour une source absente.
La dernière date de readiness broker reste distincte de la disponibilité HTTP.

Les sources GET sont `/status`, `/runs`, `/monitor/events` du contrôleur,
`/status` du superviseur, `/api/info`, `/api/session/active` et `/api/mcp` d'OpenCode.
Les réponses JSON sont bornées à 2 MiB. La page distingue santé HTTP,
activité native, attentes métier et gate ; aucun heartbeat ne prouve un jalon.
Les données anciennes portent la date de leur dernier succès.

Les changes actifs sont lus uniquement dans `openspec/changes/`, et les
archives seulement pour les changes référencés par les RUN. Les liens
symboliques sont refusés. Les documents sont limités à 256 KiB ; les listes
sont bornées. Les cases Markdown de `tasks.md` déterminent X/Y, hors blocs
de code clôturés ou indentés, avec au plus 1999 tâches. La page montre les
libellés comme texte. Le compteur est documentaire ; phase, dernier jalon
prouvé, état du RUN et gate restent indépendants. Une source manquante ou
ambiguë reste indisponible et les listes tronquées sont signalées dans l'API.

Qualification de l'interface : `node tests/web-monitor-browser.mjs`, avec
`TMPDIR` pointant vers un dossier de travail autorisé. Le script utilise les
binaires Chromium/chromedriver et Firefox headless, sans dépendance tierce,
avec données et profils isolés. Les captures et le résultat JSON sont écrits
dans ce dossier ; les services et RUN de production ne sont pas sollicités.


### Cycle du RUN, ETAT et versions observées

Le module partagé `cgpt-approval-bridge-run-steps.mjs` reste en 2.1.10. Le
contrôleur et le moniteur l'importent ; le catalogue stable est le suivant :

| Position | stepId | Nom |
| --- | --- | --- |
| 1/11 | INITIALIZATION | Initialisation |
| 2/11 | PREFLIGHT | Prévol |
| 3/11 | ANALYSIS | Analyse |
| 4/11 | SCOPING | Cadrage |
| 5/11 | SPECIFICATION | Spécification |
| 6/11 | IMPLEMENTATION | Implémentation |
| 7/11 | VERIFICATION | Vérifications |
| 8/11 | REVIEW | Revue |
| 9/11 | ARCHIVING | Archivage |
| 10/11 | STATISTICS | Statistiques |
| 11/11 | CLOSURE | Clôture |

Après armement, le producteur lit GET /runs/<run_id>/job puis déclare l'étape
avec POST /runs/<run_id>/job/progress : stepId, stepStatus et
expectedStepSequence. La route historique accepte les mêmes champs.
stepStatus vaut IN_PROGRESS par défaut, ALREADY_COVERED ou NOT_APPLICABLE.
expectedStepSequence est la séquence observée, zéro sans lifecycle. Une
réémission identique de la dernière déclaration avec sa séquence attendue
précédente est idempotente. Une séquence périmée ou un identifiant inconnu
est refusé avant mutation. Une transition en cours peut donner HTTP 409.

Le contrat persiste lifecycle schéma 1, sequence et history ; chaque entrée
contient sequence, id, status et at, date attribuée côté contrôleur. Les cent
derniers passages sont conservés, avec séquence totale et troncature visible.
La dernière entrée est l'étape courante. Les retours 7→6 et 8→6 sont autorisés ;
la position ne prouve pas l'achèvement des précédentes. Les étapes déjà
couvertes ou non applicables gardent leur position. Les anciens jobs sans ce
champ restent inconnus. Un champ présent invalide refuse la restauration
sans réparation. Réarmement du même job et récupération du même RUN conservent
l'historique ; un nouveau job démarre sans déclaration. Un échec de persistance
ne publie pas la nouvelle étape. Après gate validé, les déclarations sont
refusées. Aucune étape ne décide, ne permet une opération ou ne ferme le gate.

Les vues JSON/SSE du moniteur portent stepCatalog, componentVersions et, par
RUN, step, stepHistory, stepSequence, stepHistoryTruncated et operationalState.
Le journal filtré porte lifecycle-step-changed avec stepId, stepStatus et
stepSequence. Le tableau utilise ETAT et ÉTAPE ; l'ancienne PHASE et l'état
observé sont regroupés sous ETAT. La phase WORK/REPORT reste dans le détail.
ETAT est RUNNING pour un job armé sans attente, WAITING pour une décision ou
ressource attendue sans blocage supérieur, PAUSED ou STOPPED pour une suspension ciblée, BLOCKED ou
DEGRADED selon les causes observées, DONE après gate TERMINÉ validé, RELEASED
pour une réservation libérée, IDLE pour un job désarmé non terminal, UNKNOWN
sans preuve fraîche. Les étapes et cases cochées ne déterminent pas ETAT.

Les versions viennent de status.version du contrôleur et du superviseur,
brokerReadiness.server_version et global/health.version d'OpenCode. La version
du moniteur vient de son module. Seules les valeurs SemVer bornées sont
exposées ; une absence reste indisponible. Les cartes conservent leur date de
dernier succès et signalent les versions connues provenant d'une source
ancienne. Les fichiers DEVOPS.md et la version du moniteur ne remplacent
jamais une version d'exécution inconnue.

### STATS et maintenance des historiques — 1.10.7

Le menu gauche affiche MONITOR et STATS avec sélection accessible et fragments
`#monitor` / `#stats`. STATS consulte toutes les cinq secondes, uniquement
lorsqu'elle est affichée et sans chevauchement, `GET /api/statistics` du
moniteur. Cette route relaie uniquement `GET /statistics/dashboard` du
contrôleur avec `selection=current|last|24h|7d|30d` et `runId` optionnel.
Les sources proviennent des magasins JSON existants, pas d'une lecture privée
par le serveur web. Broker et superviseur n'ont pas d'historique indépendant
inventé : seules leurs métriques relayées sont présentes. Les réponses
projetées restent sous 1,8 Mo, au plus 50 sources et 200 contextes par source,
avec troncature signalée. Événements bruts, sessions, preuves et empreintes de
comptes sont exclus. Les cumuls par contexte portent « hors fenêtre ».

Les routes POST `/api/statistics/retention/preview` et
`/api/statistics/retention/purge` relaient seulement les routes propriétaires
`/statistics/retention/preview` et `/statistics/retention/purge`. Preview
accepte exactement `{days}` parmi 1, 3, 7, 30, 365 ; purge accepte exactement
`{token, confirm:true}`. La borne UTC est fixée à la prévisualisation : seules
les dates strictement antérieures sont admissibles. Le jeton opaque expire
après cinq minutes ; vingt prévisualisations/reçus au plus sont retenus en
mémoire. Répéter un jeton confirmé encore retenu retourne le même reçu ; un
redémarrage ou une éviction exige une nouvelle prévisualisation. Une dérive
des candidats ou protections refuse la confirmation.

`cgpt-approval-bridge-statistics-maintenance.mjs` retire seulement les anciens
contextes terminaux et tentatives non actives de controller-statistics.json,
et les événements, segments, catalogues et jeux importés admissibles de
controller-observations.json. Les contextes RESERVED ou courants du registre,
même terminaux, sont protégés ; segments mixtes et jeux protégés sont conservés
entiers. Les agrégats globaux cumulatifs non décomposables restent conservés.
La purge des segments diminue la couverture sans transformer une lacune en
inactivité. La rétention native reste de 30 jours / 200000 éléments par famille.

La maintenance sérialise imports et purge, draine les écritures, puis remplace
chaque magasin atomiquement dans une courte section synchrone sans événement
concurrent. Les fichiers restent privés et les liens sont refusés. Les reçus
exposent les suppressions confirmées par magasin ; `partial-failure` indique
un échec partiel et `durability-uncertain` un remplacement visible dont la
synchronisation du répertoire n'a pas été confirmée. Aucun succès global
n'est annoncé dans ces cas. La suppression est irréversible sans sauvegarde
préalable. Aucun fichier opérationnel ni preuve métier n'est supprimé et
aucune purge automatique n'est ajoutée.

Ces POST exigent Content-Type application/json, `X-CAB-Statistics: 1`, Host
loopback au port du service et une origine cohérente si présente ; le moniteur
exige Origin identique. Corps limités à 4096 octets, vingt requêtes statistiques
simultanées au maximum sur le moniteur, timeout de source configuré et délai
d'inactivité de réception de cinq secondes. Aucun chemin ou URL arbitraire
n'est accepté. Les erreurs attendues sont filtrées sans contenu brut.


Dans Espace de travail, seule la ligne du job est surlignée : fond jaune pour
WAITING, rouge pour BLOCKED. Le code ETAT reste visible et la sélection garde
son repère bleu. Une cause de blocage ou HUMAN_REQUIRED est prioritaire sur
une demande en attente ; un passage à UNKNOWN retire la couleur d'état courant.


### Démarrage du service web par /CAB start — 1.10.7

La référence distribuée `skills/approval-bridge/references/monitor-service.md`
définit l'installation différée et la vérification. Dès la résolution du workspace,
/CAB start et toute entrée ou reprise de session de codage pilotée autorisée
préparent ou vérifient le moniteur avant PLLM, santé OpenCode et prévols modèle/MCP,
même si contrôleur et superviseur sont déjà actifs. La tentative bornée et son
bilan précèdent les contrôles amont ; leur échec ne provoque aucun arrêt du
moniteur. Le fichier monitor.env est distinct de controller.env ; il reste
non secret et privé. Les variables existantes et le port configuré sont
préservés. Une instance active conforme n'est ni modifiée ni redémarrée ; une
instance active divergente n'est jamais remplacée ou réaffectée implicitement.

L'unité n'est pas activée au login. Une installation inactive réussie est
suivie de systemctl --user daemon-reload, puis systemctl --user start
cgpt-approval-bridge-monitor.service. Le succès exige un service active, la
page GET / et GET /api/snapshot avec version 2.1.10 et identity.workspace égal
au workspace canonique attendu. L'identité est publique et non secrète ; elle
reste disponible sans aucune source amont. Une simple réponse d'un port occupé
ne prouve pas l'identité du service. Aucune ouverture du navigateur n'est requise.

Le statut du monitoring et son URL réelle sont affichés séparément du statut
CAB. Un échec de monitoring n'arrête ni ne redémarre les autres briques et
ne change pas leurs préconditions de CAB_ACTIF. /CAB stop et le reset conservent
le moniteur, ses sources, sa configuration et ses connexions. Les contrôles
d'identité sont en lecture ; aucune déclaration d'étape, purge statistique,
permission ou relance n'est déclenchée. Le lancement manuel reste disponible.
La préparation SCM n'exécute aucun démarrage ou déploiement sur le profil réel.

### Gestion du moniteur — 1.10.7

Le module monitor-management est partagé avec le contrôleur. Les POST
/api/manage/catalog et /api/manage/service exigent JSON, x-cab-monitor: 1,
origine identique et champs fermés ; corps limité à 4096 octets et une action
à la fois. Aucune cible système ou chemin arbitraire ne vient du navigateur.

Le catalogue utilise OC_Codex_MONITOR_STATE_DIR, répertoire parent absolu
(alias OC_CGPT_), ou ~/.local/state/cab-approval-bridge-monitor par défaut,
puis un sous-dossier SHA-256 du workspace. catalog.json est limité à 2 Mio et
2000 lignes, schéma protégé 1, nouveaux fichiers et dossiers créés en 0770. Les écritures
sont verrouillées par création exclusive, synchronisées et remplacées
atomiquement. Liens, corruption et lecture impossible bloquent les mutations.
Un verrou abandonné exige une réconciliation explicite ; il n'est pas effacé
automatiquement. Aucun magasin CAB ni fichier OpenSpec observé n'est modifié.

Un RUN doit être libéré DELIVERED/ABANDONED, sans activité native, mandat ou
demande ; un job legacy doit être désarmé et son gate validé. Un change doit
être terminé documentairement ou déjà archivé OpenSpec, sans RUN non terminal
associé. Les sources contrôleur, registre et sessions doivent être fraîches
et les listes complètes. La génération du RUN et l'empreinte documentaire
du change distinguent les reprises. Archive conserve la projection publique ;
delete masque la ligne après confirmation ; restore rétablit seulement
l'affichage d'un RUN archivé. Les nouvelles générations restent visibles.

Les seules unités sont cgpt-approval-bridge-controller.service,
cgpt-approval-bridge-supervisor.service et cgpt-approval-bridge-monitor.service.
systemctl --user est appelé sans shell, avec un délai de 10 secondes. Un
service inactif prouvé peut démarrer ; arrêt/redémarrage des briques CAB
exigent /monitor/lifecycle/prepare sur le contrôleur. La garde temporaire
exige workspace exact, absence de RUN réservé, job armé, demande ou effet
non résolu, sessions natives inactives et aucune permission native en attente.
Elle bloque les POST concurrents, refuse une mutation déjà en vol, expire
sous 30 secondes et se libère par /monitor/lifecycle/release avec son jeton.
Les réponses de statut contrôleur/superviseur ajoutent workspace et pid pour
vérifier le MainPID systemd. Le broker utilise seulement les POST natifs V2
/api/experimental/mcp/cgpt-validation/connect et /disconnect avec directory
explicite et Basic Auth, puis vérifie /api/mcp. Ces actions ne redémarrent pas OpenCode et ne purgent rien.

Le Web exige son propre MainPID systemd. Sa réponse HTTP 202 précède la
commande restart --no-block ; le navigateur confirme une nouvelle startedAt
après reconnexion, sinon annonce le résultat non confirmé. Le lancement
manuel conserve un diagnostic explicite d'unité non gérée. Les erreurs ne
sont pas présentées comme des succès. Une libération de garde non confirmée
est signalée avec son expiration ; un contrôleur remplacé perd sa garde
en mémoire. Aucun appel LLM ni activation au login n'est ajouté.

## Maintenance de récupération gelée — 1.10.10

Le profil explicite `frozen-recovery-controller` de update.mjs prépare la
fermeture d'imports du contrôleur et la sauvegarde de ses seuls artefacts.
Son fichier JSON privé, fourni par `--frozen-proof-file`, contient
transactionId, authorization, target, originalManifest, expectedBuildDigest
et preservedProcesses (opencode, broker et web, null si Web inactif).
target lie runId, jobId, expectedSessionId, candidateSessionId, recoveryId,
preflightRequestId, approvalId, reservationVersion et contextId. Toutes ces
valeurs sont vérifiées, pas reconstruites depuis un ancien résumé.

Les deux sessions doivent être inactives. Seule la candidate exige Bash ASK ;
le DENY de l'ancienne session révoquée est conservé. Le préfixe de prepare,
les essais antérieurs et leurs empreintes sont vérifiés. La demande PENDING
doit correspondre au propriétaire et à l'opération PREPARED, sans accès,
permission, effet natif ou décision approved. Les pairs doivent atteindre
leur frontière sûre ; un autre PENDING ou une récupération pair bloque.

L'original 1.7.1 fournit le vrai DRAINING et son refus HELD reste enregistré.
BOOTSTRAP_HELD est une autorité privée nouvelle et distincte, limitée à
60 secondes. Le journal lie autorisation, fichiers/stage/sauvegardes,
manifeste, identités des processus, jobs, réservations et préfixes natifs.
Le verrou update exclut une autre transaction. Une dérive suspend le flux.
Le superviseur puis le contrôleur gérés sont arrêtés ; OpenCode, le broker
et le Web restent en place. Le verrou de registre est contrôlé pendant la
bascule. Aucun ancien fichier runtime n'est restauré.

POST /coordination/maintenance/adopt reçoit seulement transactionId et
sealDigest. Il lit le journal privé attendu, recontrôle code chargé, ancien
PID disparu, nouveau PID, preuves natives et génération DRAINING, puis
confirme le véritable HELD. La libération commune suit les mêmes contrôles
et conserve job.recovery. Les autres usages de checkCohort restent stricts.

OC_Codex_MAINTENANCE_STATE_DIR peut choisir cette racine absolue privée hors
workspace ; défaut : ~/.local/state/cab-approval-bridge-update/frozen-controller.
Modes 0770 ou anciens modes compatibles, propriétaire courant et absence de liens sont
exigés. Un chemin fourni dans le corps HTTP n'est jamais suivi.

Le profil exige des pairs sous PAUSE explicitement autorisée pendant toute
la transition mixte. Après complete, aucun nouveau mandat métier n'est
approuvé avant une maintenance ordinaire distinctement autorisée alignant
réellement les quatre briques en 1.10.10, puis une reprise explicitement validée.
Cette seconde maintenance peut reconnecter le broker et relancer le Web :
elle n'est pas incluse dans le profil gelé ou dans la préparation source.

Les compteurs pending globaux, par RUN et par session doivent être cohérents
et attribuer la seule demande au prévol ciblé. Un écart reste bloquant, sans
déduire sa cause ni annuler une demande inconnue. Une publication fraîche est
requise après chargement ; le profil attend la télémétrie du broker conservé.

Le profil qualifie temporairement contrôleur 1.10.10 avec broker, superviseur
et Web 1.7.1 conservés. packageVersion, runtimeVersions, maintenanceBuildDigest
et frozenRecoveryMaintenance distinguent paquet et processus. La preuve
isolée va jusqu'au prévol neuf once/exit 0 et complete avec le même broker
original. Elle ne vaut pas déploiement global 1.10.10 ni test du produit consommateur.
Une version préservée inconnue ou différente est refusée. Le mode ordinaire
update conserve ses contrôles et ses opérations de cycle de vie propres.

Le repli remet seulement les artefacts compatibles. ROLLED_BACK_FROZEN peut
laisser DRAINING/HELD sans reprise nominale ; ROLLBACK_FAILED reste explicite.
Après un reçu REJECTION_ONLY, aucun ancien lecteur incompatible n'est
réinstallé. --rollback est refusé pour ce profil : il ne doit pas être
interprété comme une nouvelle maintenance. Toute reprise utilise le même
journal et refuse une preuve expirée ou altérée.

## Mise à jour forcée des briques CAB — 2.1.6

`/CABU` charge CAB.md et déclenche `/CAB update`, seule procédure de mise à
jour. Le plugin valide manifeste, skill, référence, updater, versions, imports,
syntaxe, destinations et empreintes, puis prépare un journal privé et des
sauvegardes atomiques. La version courante est 2.3.2 ; tout downgrade reste
refusé. Les fichiers d'environnement, secrets, drop-ins et sources du projet
piloté ne sont jamais modifiés.

CABU prépare et vérifie le jeu à chaud, compare les empreintes et les processus,
puis ne bascule que les composants nécessaires. Un jeu conforme ne subit
aucune coupure. Le transfert compatible préserve demandes, décisions, accès et
baux ; une réponse réseau perdue reprend le même reçu sans rejeu de once.
OpenCode reste ouvert. Le broker n'est reconnecté que si nécessaire ; sa
readiness et les versions réelles sont vérifiées. L'absence prouvée d'OpenCode
permet `INDISPONIBLE` pour sa version chargée, sans en déduire un succès natif.
Le repli restaure les artefacts, jamais un ancien état métier. Les mesures
séparent préparation, bascule et indisponibilité observée ; aucune unité
n'est activée au login.

Le mode managed-release conserve les liens relatifs internes et les anciennes
releases, avec bascule atomique après l'arrêt des unités. Le profil
frozen-recovery-controller et la politique explicite reuse-readonly restent des
procédures distinctes avec leurs preuves et restrictions propres.

Le module approval-metadata effectue seulement des GET sur la session technique
et ses messages pour projeter une sortie broker_health déjà disponible. Sa
sortie filtrée conserve null pour les identités absentes et marque l'observation
historique. Il n'accède pas au magasin privé et n'effectue aucune attribution,
annulation ou preuve actuelle d'absence d'effet. Une inconnue reste bloquante.

## Broker externe en lecture seule — 1.10.10

update.mjs ajoute brokerPolicy=reuse-readonly avec layout=managed-release et
preuve privée brokerProof. broker-artifact-proof.mjs vérifie les trois modules
Python réguliers, sans liens/alias, UID/GID déclarés, empreintes identiques au
paquet, entrée réelle et identité du broker enfant du même OpenCode. Les
versions réellement chargées et les versions des artefacts sont séparées.
Les sources broker n'entrent jamais dans les destinations, stage, sauvegardes
restaurables, compilation sur place ou bascules de liens.

Le journal persiste disconnectIntentAt avant l'appel de déconnexion. Après
cette frontière, une erreur conserve HELD et READONLY_RECOVERY_REQUIRED ; le
rollback manuel est refusé et la même transaction peut être reprise vers le
jeu cible, après recontrôle du registre, des PAUSE, sources et identités.
La réussite exige nouveau processus/instance broker, readiness fraîche,
versions actives cibles, même OpenCode et mêmes identités métier. Les modes
par défaut et les gardes retry/prévol/ASK/once restent conservés. La référence
component-update.md précise le JSON et les options CLI.

## Réservations des environnements de test et vue Web — 1.10.7

L’autorité d’un RUN avec réservation par tentative peut ajouter Chromium ou
Firefox lors de l’Implémentation ou des Vérifications via
`run.browser_resources.amend`. La commande reçoit le projet, le RUN, le SID,
la génération, un identifiant de demande stable, l’empreinte de cadrage,
les clés `browser:chromium` ou `browser:firefox` et la référence de
l’autorisation explicite. CAB conserve un reçu corrélé. La nouvelle tentative
réserve les navigateurs selon le mécanisme commun. Le gel, un effet indéterminé
ou une bascule TED encore protégée suspendent l’amendement.


Le contrôleur expose `testResourceProtocol: test-resources-v1`. Le registre 4 accepte la collection optionnelle `testReservations`, créée au premier usage avec identités RUN/contexte/génération, ensemble canonique, ordre FIFO, token/fencing et reçus. Une acquisition complète est atomique ; Docker utilise `docker:<identité-moteur>` et LXC `lxc:<identité-hôte>/<identité-instance>`, sans secret. Ces clés représentent des identités physiques résolues explicitement par le propriétaire ; aucun alias inconnu ne doit être déclaré indépendant.

Les routes `/runs/<runId>/test-resources/acquire`, `/release`, `/cancel`, `/reconcile` et la consultation GET sont détaillées dans `plugins/cab-approval-bridge/skills/approval-bridge/references/concurrent-runs.md`. Les accès de commandes restent temporaires. Avant once, leur manifeste Docker/LXC exige la réservation détenue et réconciliée. Les résultats natifs filtrés et une séquence durable prouvent l'ordre tests, nettoyage puis vérification ; chaque opération garde sa décision propre. La restitution exige les deux commandes distinctes réussies par environnement et les preuves examinées par l'orchestrateur. CAB n'interprète pas les sorties pour certifier seul le nettoyage physique. Les révisions de test restent suivies mais ne créent pas d'écritures de code à publier. Les réservations survivent aux interruptions et bloquent publication, changement de génération et gate tant qu'elles ne sont pas restituées. Une ancienne version ne peut relire un registre enrichi sans conversion explicitement autorisée.

Le navigateur propose Manuel, 1s, 3s, 7s, 30s, 1m, 5m, 10m et 30m, avec 1s par défaut et préférence locale. Il applique les snapshots à cette cadence, conserve le SSE et la collecte serveur partagés, et dispose d'Actualiser. Manuel n'applique pas les snapshots SSE ; seules la première lecture et la commande explicite actualisent la vue. Les récupérations ne se chevauchent pas et une erreur conserve la dernière vue.

L'en-tête place Dernière vue et Collecte/vue sur une seule ligne après l'identité du workspace ; la ligne reste défilable au clavier sur petit écran, sans débordement du document.

Les tableaux RUN et Changes trient une copie filtrée par nombre absolu de tâches cochées décroissant, puis changeId (collation française) et runId. Un RUN utilise son change lié ; un avancement indisponible reste inconnu et suit les valeurs connues, y compris zéro. Le snapshot et la sélection ne sont pas modifiés par le tri.

La fraîcheur affichée des autres sources et RUN est calculée à generatedAt du snapshot appliqué, sans vieillir artificiellement les états, compteurs et détails entre deux vues. Une source déjà périmée ou indisponible reste signalée. Les commandes de gestion conservent un contrôle distinct à l'horloge courante avant envoi, en plus des gardes serveur.

La carte Web utilise le dernier snapshot valide appliqué par ce navigateur : Disponible pour un âge strictement inférieur à 1 800 000 ms, Non observé ensuite. Un timer local affiche l'expiration même en Manuel. Une ouverture SSE, un HTTP échoué ou un snapshot invalide ne renouvelle pas ce succès. Aucun réglage système ou nouvelle variable d'environnement n'est ajouté.

Les navigateurs externes de test déclarés dans DEVOPS.md, actuellement Chromium et Firefox, suivent aussi ce cycle avec les clés `browser:<hôte>/<navigateur>`. La réservation reste détenue jusqu'à fermeture des sessions WebDriver/BiDi et processus, libération des ports et profils temporaires du change, nettoyage puis vérification distincts. Les sessions utilisateur préexistantes sont préservées. Les ensembles navigateur/conteneur sont acquis atomiquement ; des mécanismes indépendants peuvent avancer.

## Sélection du modèle de codage — 1.10.7

Appliquer [la politique de modèle](plugins/cab-approval-bridge/skills/approval-bridge/references/model-policy.md) : un modèle explicite du prompt garde sa priorité ; sinon PLLM en mode automatique. Sans raisonnement explicite, demander medium ; si cette variante est indisponible, demander high sur le même modèle avant la politique PLLM suivante. Un modèle imposé incompatible bloque. Le catalogue public et les variantes réelles ne remplacent pas le prévol exact. Le choix validé est persisté et transmis explicitement lors des reprises ; broker et moniteur restent sans sélection LLM, et le validateur Codex conserve son rôle distinct.

OC_Codex_PLLM_CATALOG désigne exclusivement le pllm-current.json public du skill actif par chemin absolu, avec alias OC_CGPT_PLLM_CATALOG seulement si le nom principal est absent. Le lecteur refuse symlinks, fichiers non réguliers, liens multiples, taille supérieure à 2 Mio, schéma ou priorités invalides. POST /model-policy/resolve est sans effet fournisseur. POST /job/arm avec modelSelectionProtocol=pllm-auto-v1 vérifie modelSelection et modelPreflight, puis persiste codingModel. Les contrats et limites sont dans la référence model-policy.md. Les reprises transmettent explicitement model et variant à l'API OpenCode. Les nouveaux champs de job restent optionnels pour la lecture des états historiques.

## Borne de lecture du registre de maintenance — 1.10.7

Le client ordinaire de update.mjs accepte 16 Mio seulement pour GET /runs exact et pour la lecture privée de controller-runs.json sous autorité de maintenance. Les autres réponses gardent 2 Mio et les autres fichiers 4 Mio. La borne est contrôlée avant utilisation du JSON ; aucune entrée n'est filtrée ou purgée pour réduire la taille. Les contrôles métier, de propriétaire et de processus restent identiques.

## Compatibilité historique et réparation du candidat — 1.10.7

Le lecteur générique de ressources conserve les clés logiques historiques des révisions, opérations terminées et accès libérés. Le cycle test-resources-v1 vérifie toujours les identités canoniques lors des nouvelles acquisitions et la réservation détenue avant permission. Les contrôles de fichiers, symlinks et hardlinks restent inchangés.

cgpt-approval-bridge-forward-repair.mjs est limité au remplacement qualifié du lecteur runs.mjs dans READONLY_RECOVERY_REQUIRED, avec managed-release à liens de fichiers. Il exige le même HELD SHARED_MAINTENANCE, PAUSE, jobs inchangés, broker déconnecté, quiescence native et processus OpenCode conservé. Le plan privé conserve reçu et stages initiaux, refuse toute autre modification de code et prépare une nouvelle release immuable. Après interruption, le même plan est réutilisé ; aucune restauration de registre n'est effectuée. L'updater ordinaire garde la responsabilité de reconnecter, vérifier les quatre versions et libérer le gel. La procédure et ses arguments sont dans component-update.md.

La preuve de filiation broker parcourt les enfants de tous les threads du processus OpenCode déclaré, déduplique les PID puis conserve les contrôles UID, PPID, lancement Python exact, point d'entrée, identité et unicité. L'identité OpenCode est recontrôlée après découverte ; seule la disparition concurrente d'un thread est tolérée. Aucun environnement ou argv brut n'est exposé.

## Budget de lecture défini par la session — 1.10.7

La session de pilotage fixe explicitement `providerMaxBytes` en octets dans le corps de `POST /model-policy/resolve`, puis répète ce champ dans `modelSelection` lors de l'armement négocié. Exemple de structure : `{ "model": "<fournisseur>/<modèle>", "reasoning": "medium", "providerMaxBytes": <budget_entier_en_octets> }`. La valeur appartient à la session ; CAB l'applique exactement au seul `/api/provider` de cet appel et n'ajoute pas de plafond fixe. Elle doit être un entier sûr strictement positif ; null, chaîne, fraction et dépassement d'entier sûr sont refusés avant observation.

En omission, le défaut compatible reste 2 Mio. Les observations de sessions/messages et le fichier public PLLM gardent leurs bornes distinctes de 2 Mio. Le budget n'est pas global, ne se transmet pas implicitement à un autre appel et ne change aucun modèle ou job déjà armé. Les flux trop grands sont interrompus avant parsing et refusés avec `model-observation-too-large`. Aucun corps /provider, paramètre privé ou erreur brute ne doit être copié dans une sortie, un rapport ou un job. Le prévol exact, les permissions et les gardes de modèle restent inchangés.

## Raccord du catalogue et schéma natif — 1.10.7

prepareControllerModelPolicy et son CLI distribué préparent le patch public du contrôleur sans effet. Les options explicites restent prioritaires ; la racine du skill actif est fournie par la session, sans exploration privée. La commande /CAB transmet ce patch à la configuration lors d'un démarrage autorisé et exige une résolution réussie avant nouveau job. Les bornes du catalogue, providerMaxBytes et des autres observations restent inchangées.

catalogProviderID rapproche exclusivement opencodego vers le natif unique opencode-go en absence d'identité exacte. Le sélecteur contrôle ensuite connexion, modèle et variantes ; logicalProviderID conserve la provenance avec le digest original. Le contrôleur utilise le même rapprochement pour les preuves d'indisponibilité. L'extracteur commun de variante exige un champ parent valide et la cohérence de parent.variant, parent.model.variant et assistant.variant présents, sans modifier les autres gardes. Les contrats historiques sans logicalProviderID restent lisibles ; le repli vers un ancien lecteur strict après un nouvel armement n'est pas qualifié. Voir la référence model-policy.md pour les opérations de raccord autorisées.

### CABU 2.1.6 : coupure courte et reprise

CABU délègue au seul updater de `/CAB update`. La préparation, la compilation
et les sauvegardes précèdent la coupure. Les validations syntaxiques peuvent
être réutilisées uniquement pour le même contenu et le même validateur ; les
empreintes des sources, stages et destinations restent vérifiées à chaque appel.
Les fichiers prêts sont préparés sur le système de fichiers cible ; la coupure
contient principalement les arrêts, renommages et redémarrages. systemd est
rechargé lorsque les unités changent, sans activation au login.

Les RUN ne sont ni avertis, ni placés en PAUSE, ni modifiés. L'absence du
transport bloque leurs nouvelles opérations CAB ; les effets déjà lancés côté
OpenCode peuvent continuer. Au retour, les états durables sont restaurés et les
effets inconnus restent protégés jusqu'à réconciliation, sans rejeu de once.

Les trois services doivent servir 2.3.2 en fin de transaction. OpenCode actif
exige une déconnexion/reconnexion native du broker et une readiness fraîche
portant la version cible. Une API ou une reconnexion non vérifiable interdit
le succès ; seule l'absence prouvée d'OpenCode autorise un broker runtime
INDISPONIBLE. Les durées preparationMs, unavailableMs et totalMs sont publiées ;
la cible est moins de cinq secondes de coupure dans le banc contrôlé.

Le broker MCP unique appartient à la location serveur OpenCode, découverte via
GET /api/location sans en-tête de projet. Les requêtes MCP utilisent cette
location ; les requêtes de session gardent le workspace du RUN via
x-opencode-directory. Ne pas créer un deuxième broker dans un projet distinct.

### Identité et garde d'installation — 2.1.6

La garde cab-source vérifie le manifeste du plugin CAB et son égalité avec le
paquet installé. Le dossier source conserve son chemin cab-approval-bridge ;
son nom technique ne détermine pas le namespace public. Les identifiants
publics de référence figurent dans README.md.

## Codes de lot dans le moniteur

Les tableaux RUN et CHANGE affichent « codes de lot » en deuxième colonne. Le
code provient du début du premier titre Markdown de niveau 1 de `proposal.md`,
hors blocs de code : par exemple `# PA01 — Composition PA`. Il comporte de une
à dix lettres majuscules puis de deux à quatre chiffres, seul ou suivi d'un
séparateur explicite (`—`, `–`, `-`, `:`) et d'un intitulé. Sans code reconnu ou
sans document admissible, la cellule reste vide. Le RUN reprend le code de son
change corrélé, y compris une archive référencée. Le tri et les actions restent
identiques. Cette évolution source 2.1.6 ne prouve pas une mise à jour active.


## Prévol du credential et installation mixte — 2.1.6

Avant toute coupure, l’updater vérifie le credential privé attendu par les trois unités. Un fichier absent, non régulier, lié ou insuffisamment protégé produit un diagnostic `update-credential-*` avant arrêt et remplacement. Aucun mot de passe n’est demandé au modèle.

Si DEVOPS.md déclare OPENCODE_PASSWORD dans le project.env du projet concerné, le développeur peut autoriser le raccord en passant explicitement `--opencode-password-env-file <workspace>/project.env` (ou le project.env du workspace des services). Le processus local n’extrait que cette affectation littérale, ignore les autres clés et ne charge jamais le fichier dans le shell. Doublons, valeur vide, échappements et interpolations sont refusés. Un credential existant différent reste intact ; aucun remplacement implicite n’est permis. Le credential créé en 0770 reste conservé après repli et n’est pas copié dans les sauvegardes d’artefacts. Aucun secret ni empreinte du secret ne figure dans les sorties, arguments, environnement ou reçus.

Cette option est facultative : les projets sans OpenCode ou session pilotée n’ont pas à définir OPENCODE_PASSWORD. Sans option, le credential privé existant suffit et aucun project.env n’est lu. Cette préparation source ne provisionne rien dans le profil réel.

Pour une installation mixte, utiliser `--broker-policy cab-source --layout managed-release` : le broker dans src/ reste ordinaire ; seuls les scripts des services et le Web utilisent les releases gérées. Les anciens liens et releases sont sauvegardés et restaurables ; aucune conversion manuelle des liens n’est nécessaire. `--service-workspace` conserve le workspace réel des services.

Un échec après coupure expose `failureCode`, `serviceFailures` (composant, ActiveState, SubState, Result, ExecMainStatus), `transactionId` et `recoveryPhase`. Un code 243 désigne un échec systemd CREDENTIALS avant Node.js. Un retour 0 de systemctl start seul ne prouve pas la santé de l’application. La cause filtrée reste dans le reçu après repli, sans sortie brute du journal ou de systemctl.

### Compatibilité des catalogues PLLM — 2.1.6

CAB accepte strictement le schéma 2 à six politiques et le schéma 3 à sept politiques, sans réécrire le catalogue. Les priorités, dates, sélection courante, medium et prévol natif restent contrôlés ; mode7 peut être sélectionné puis conservé dans le job. Les jobs existants conservent leur choix hors transition explicite qualifiée à chaud. Le raccord utilise le catalogue public du skill actif, vérifié par /model-policy/resolve avant nouveau job. Aucune activation ou réussite de CAB test n’est déduite de la qualification source.

### Pagination et prévol natif V2 — 2.1.6

Le client n’envoie order que sur la première page et conserve les curseurs opaques. Le prévol peut corréler un échange natif unique complet lorsque l’utilisateur omet le modèle : la réponse assistant fournit alors le modèle/variante réellement utilisés, avec les dates et gardes habituelles. Aucun champ utilisateur n’est inventé. Les échanges ambigus ou contradictoires restent refusés. La preuve héritée et le choix des jobs existants sont conservés.

## Fermeture technique liée à OpenCode — 2.1.6

`cgpt-approval-bridge-process-lifecycle.mjs` suit le PID retourné par `/api/info` authentifié et son starttime dans `/proc/<pid>/stat`, sans lire commande ou environnement. Le contrat concerne le serveur et les services dans le même espace de PID local. Avant rattachement, CAB attend une identité vérifiable. Après rattachement, absence, zombie ou starttime différent établissent la fin du serveur ; une erreur de lecture non probante produit seulement un diagnostic filtré. HTTP/SSE seuls ne décident jamais de la fermeture. Aucun autre PID n’est adopté automatiquement.

Le contrôle non recouvrant a une cadence de 500 ms. Les trois services arrêtent leurs admissions et minuteries, annulent les transports et ferment HTTP ; les gestionnaires déjà admis et écritures techniques sont drainés. Le contrôleur ferme les contextes, attend leurs App Servers enfants puis les statistiques et la fin du helper `registry-lock.py` avant de sortir. Le superviseur annule ses observations/reprises et termine ses écritures de suivi. Le moniteur reste indépendant d’une panne CAB isolée mais ferme avec son serveur OpenCode prouvé disparu.

Le nettoyage est borné à quatre secondes après détection, avec une cible de cinq secondes depuis la fin du serveur dans le banc contrôlé. Le succès sort 0 ; un nettoyage incomplet sort 78 avec diagnostic. `RestartPreventExitStatus=78` évite alors une boucle de relance sans masquer l’échec ; les autres pannes gardent `Restart=on-failure`. L’arrêt est idempotent, y compris avec un signal simultané. Le broker termine sur EOF MCP avec annulation des seules attentes en mémoire, conservation du magasin et libération de son verrou.

Ni gate, ni job, ni réservation ou gel n’est libéré par cette fermeture. Les décisions consommées et les protections d’effets inconnus restent conservées ; aucune permission once n’est rejouée. Les écritures de déconnexion et statistiques ne valent pas clôture métier. La remise en service est explicite et soumise à réconciliation. Le banc utilise ses propres processus, RUN et gel ; aucune installation ni activation réelle n’est effectuée.

Le sceau de maintenance BOOTSTRAP_HELD utilise désormais une capture unique de l’instant de création ; expiresAt est calculé en ajoutant exactement 60000 ms à createdAt. Cette correction évite une durée artificielle de 60001 ms à une frontière d’horloge, sans modifier les contrôles de durée maximale, d’expiration, de preuve ou d’identité.

## Réconciliation des prévols rejetés — 2.1.7

La distribution courante des briques, plugins et commandes est 2.3.2.
Les preuves historiques conservent leur version. Après redémarrage,
`reconcile-rejected` permet une réconciliation humaine du rejet natif sans
effet et sans reconstruire de décision locale. Le retry ordinaire conserve
ses contrôles. Le reçu lie l'historique natif et, si nécessaire, la transaction
GLOBAL_RECONCILIATION exacte. Confirm/release exigent `authorization` et
`rejectedRecovery` (runId, jobId, recoveryId, prochain preflightRequestId,
nativeToolHash du reçu), puis recontrôlent l'historique et toute la cohorte.
Une permission, un effet, une attente, un pair occupé ou une autre récupération
non réconciliée conserve le gel. Le nouveau prévol exige décision et once
propres avant complete. CABU intervient après archivage ; les tests source
ne prouvent ni installation ni réconciliation réelle.

## Raccord Code Mode OpenCode 2.2 — 2.1.8

Le client reconnaît seulement le retour direct d'un appel MCP cgpt-validation
avec objet de données littérales. Les clés peuvent être des identifiants
statiques non cités ; les valeurs restent des données JSON. Les métadonnées
toolCalls doivent concorder et la sortie ne doit pas être tronquée. CAB
n'évalue aucun programme. La découverte search reconnue reste diagnostique.
Une transformation de résultat, une variable, un calcul, un appel caché ou
une provenance fabriquée conserve une enveloppe execute bloquante. Le sceau
couvre l'enveloppe native complète et les anciens outils directs restent
stables. Les clés de provenance internes reçues dans les métadonnées sont
écartées puis produites seulement par la projection vérifiée.

OpenCode 2.2 nomme sa commande native shell. Le client conserve sa source
native et la rattache au contrat interne bash. Il vérifie l'appel source,
la commande, l'absence de background et le workdir courant avant once. Les
permissions d'écriture relatives sont rapprochées du fichier du contexte
et de l'appel natif. Les règles shell: ask doivent couvrir le nouvel appel ;
une seule règle historique bash: ask ne suffit pas pour transmettre once.
Le drapeau executed ne prouve pas l'effet : OpenCode 2.2 termine réellement
shell et write avec ce drapeau faux. CAB exige permission once acquittée,
identité d'appel, cible, dates et résultat ; shell exige sa fin et son exit
natifs. Une fin non corrélée garde ses protections.

Le rejet réconcilié accepte les découvertes reconnues, un polling interrompu
en lecture seule et le relais natif du rejected décidé par CGPT, avec rejet
terminal exact obligatoire. Aucun ancien accord n'est restauré comme
exécutable. Qualifier avec CAB_TEST_OPENCODE=/chemin/vers/opencode-2.2
et le banc tests/native-opencode-codemode.test.mjs : serveur privé, fournisseur
synthétique loopback, broker réel, prévol et écriture sous once, puis contrôle
de disparition du broker et nettoyage. Aucune configuration ou credential
réel n'est copié. Après archive et publication, CABU précède le recovery réel.

## Découverte non autorisante — complément 2.1.9

Le diagnostic Code Mode admet aussi un unique search à données littérales
suivi du retour d'une chaîne littérale fixe. La liste toolCalls doit être
exacte, terminée, concordante et non tronquée. La projection reste
cab_codemode_discovery ; le texte, même APPROVED, n'a aucune autorité.
Une variable, un appel ajouté ou une expression inconnue conserve le refus.
Ce complément ne change ni admission MCP, ni permissions, ni once, ni fin.
La distribution commune est 2.1.10 ; les preuves 2.1.8 restent historiques.

## Édition native et attente de mandat — source 2.1.10

Le banc `tests/native-opencode-codemode.test.mjs` capture les outils transmis
au fournisseur synthétique et qualifie `edit({path, oldString, newString,
replaceAll?})` comme outil natif direct d’OpenCode 2.2. `search` décrit le
catalogue Code Mode (MCP et helpers internes annoncés) ; il ne suffit pas pour déterminer les outils natifs disponibles.
Le remplacement exact conserve décision CAB, cible unique, accès, `ask`,
`once` et contrôle du contenu final. Refus et ambiguïté sont vérifiés sans
écriture. Voir le skill CAB et la commande CAB pour les permissions V2 de
lecture seule et la séquence PATCH, lecture de contrôle, prompt.

Le superviseur d’un RUN sans mandat publie `WAITING` et
`orchestrator-mandate-required`, sans prompt au codeur. Récupération achevée,
gate ouvert et disponibilité technique ne créent aucun mandat. Le mode
historique sans RUN garde sa relance technique bornée, sans droit nouveau.
Ces résultats source ne prouvent ni activation 2.1.10, ni qualification du
choix d’outil d’un modèle réel ; CABU reste distinct et coordonné.

## Adaptations natives V2 — source 2.1.10

Le retry historique après `access_id` vide exige l’enveloppe native exacte
Code Mode, un seul appel et ses arguments concordants, `metadata.error=true`,
`truncated=false`, le refus de validation déterministe, puis un `get_approval`
natif corrélé prouvant l’absence de cette approbation. Session, RUN, génération,
commande `/usr/bin/true`, absence d’effet et nouvelle identité de prévol restent
contrôlés. Le texte libre ou le timeout seuls restent insuffisants. Le schéma
MCP refuse désormais `access_id` vide : omettre cette clé si aucun accès
existant n’est référencé. Le banc reproduit explicitement l’ancien schéma
2.1.9 pour qualifier cette récupération, avec le validateur réel inchangé.

Les vérifications d’un RUN filtrent les permissions par leurs identités de
session avant de valider leurs cibles. Une permission étrangère n’est ni
répondue ni autorisée ; une identité manquante ou une cible propre invalide
reste bloquante. Les contrôles globaux conservent leur validation stricte.

Le client expose les `tokens` et le `cost` natifs valides dans `info`, avec
`usageSource=opencode-v2`. Absence reste inconnue, zéro reste zéro ; les
métadonnées libres ne fabriquent pas ces mesures. Les événements SSE V2
`data` et `location` sont normalisés avec vérification des identités et
répertoires. Les débuts/fins d’exécution et permissions corrélés invalident
les observations de génération ; les états statistiques suivent l’activité
sans créer de décision CAB. Les mesures historiques manquantes ne sont pas
reconstruites.

## Récupération directe et pagination — source 2.1.11

Le retry historique du refus `access_id` vide reconnaît aussi les erreurs MCP
natives directes qualifiées, en plus de Code Mode : partie assistant tool pour
request_validation/get_approval, executed faux, error de type tool.execution,
itemId natif fc_ lié exactement au call_, et temps created/ran/completed
entiers positifs ordonnés. Le client dérive la provenance et l’empreinte de
la partie complète ; une marque libre ne suffit pas. Le refus déterministe,
les identités/génération exactes, `/usr/bin/true` unique, le lookup natif inconnu
corrélé, la quiescence et l’absence d’effet restent requis. Le prévol suivant
a une identité neuve dans la même candidate. Aucun -32602 n’est fabriqué et
aucun once n’est rejoué. Les autres formes restent refusées.

Pour les historiques volumineux, le client conserve le plafond de 2 Mio et
réduit par moitié la limite de la même page seulement après
`opencode-response-too-large`, de 200 jusqu’à un minimum de un. Il n’avance pas
le curseur et ne conserve aucune réponse partielle lors de cette réduction.
Les pages complètes, l’ordre, les curseurs et la borne de 100 pages restent
contrôlés ; un message unique trop volumineux échoue explicitement. Les autres
erreurs ne sont pas masquées ni réessayées par ce mécanisme. Ne pas purger
ni tronquer le transcript pour franchir cette limite.

Les tests et lectures filtrées qualifient les sources. L’activation CABU et
la récupération réelle du RUN restent des étapes distinctes, coordonnées
séparément ; les services actifs ne sont pas modifiés par cette préparation.

## Diagnostics de notification et refus avant admission — source 2.1.32

Une approbation peut rester `PENDING` alors que sa notification au contrôleur
est `FAILED`. Le champ optionnel `notification_diagnostic` expose le dernier
échec HTTP sous la forme `{http_status, error_code}`. Le code est reconnu dans
une liste fermée pour son statut ; `null` signifie inconnu. Le corps est lu
sous une limite de1024 octets, sans recopier message distant, ressources,
commande ou champ arbitraire. Le diagnostic existant `command-too-long` reste
filtré comme auparavant. La lease exacte conditionne la persistance ; un
résultat périmé n’écrase rien et une livraison réussie retire l’ancien diagnostic.
Les anciennes approbations restent compatibles sans ce champ.

Les refus de validation corrélés au RUN connu sont comptés dans
`GET /runs/<runId>/statistics`, section `contexts[].httpFailures`, y compris
lorsqu’ils surviennent localement avant admission. Chaque requête HTTP compte
au plus une fois ; les réessais sont des tentatives distinctes. Ce compteur
ne représente ni des demandes uniques, ni des décisions `REJECTED`. Une demande
non admise ne doit pas apparaître comme validation indécise. Les compteurs ne
contiennent aucun corps ou contenu métier.

Lire le diagnostic et les révisions réellement observées ; ne pas inventer
une révision0 pour une ressource non listée. Réconcilier l’ancienne demande
sans effet puis préparer une demande exacte neuve selon les règles applicables.
`FAILED` ne donne aucune décision, attribution, admission, permission ou retry
exécutable ; les corrélations, révisions, accès et `ask/once` restent inchangés.
La préparation source n’active rien. L’activation CABU coordonnée est rapportée
avec les versions des processus réels avant notification aux sessions.


## Restitution des réservations sans effet — source 2.1.32

La route explicite release-unused permet de restituer une réservation de test
HELD sans nettoyage fictif, uniquement sur autorisation humaine spécifique,
attestation exhaustive et preuves natives complètes à frontière inchangée.
Les échecs de diagnostic restent des échecs ; aucune disponibilité distante
n’est déduite. Les mutations et incertitudes conservent la restitution
ordinaire. Procédure et limites :
[référence distribuée](plugins/cab-approval-bridge/skills/approval-bridge/references/unused-test-reservations.md).
Le reçu enrichi est refusé par les anciens lecteurs stricts ; ne pas restaurer
un état ancien pour supprimer une preuve. La préparation source ne modifie
aucun RUN ni composant actif.


## Isolation des sondes et du broker partagé — source 2.1.32

La découverte serveur est envoyée sans scope de workspace. Les contrôles MCP
visent la location partagée et refusent une cible explicite divergente.
createProbeSession prépare la sonde jetable dans cette location avec deny
global et modèle explicite ; sa suppression ne touche que sa session.
Aucune panne ne déclenche de reconnexion automatique ni de redémarrage
OpenCode. La récupération d’un contexte concurrent reste explicitement
autorisée et contrôlée. Les workspaces des exemples sont génériques.
Voir [le contrat distribué](plugins/cab-approval-bridge/skills/approval-bridge/references/mcp-location-isolation.md).


## Attente du contrôleur et échec de récupération — CAB2.1.32

L’attente de la version réelle du contrôleur utilise le budget --wait-ms
existant (120000ms par défaut, borne maximale900000ms), y compris au rollback.
Un service déclaré active par systemd ne suffit pas. Un dépassement conserve
update-controller-start-unconfirmed, distinct du rechargement du broker.
Aucun délai ne remplace la vérification des versions et de la readiness.

Après la coupure, un rollback non confirmé reste ROLLBACK_FAILED, non terminal.
La reprise doit traiter le même journal avant une nouvelle transaction ;
elle ne peut pas le reclasser PREPARATION_FAILED. Ne jamais modifier le
journal pour fabriquer un succès. Les anciens journaux déjà classés à tort
par une version antérieure restent conservés comme preuves ; observer les
artefacts et processus effectivement restaurés séparément, sans réécrire
leur historique. Les RUN, demandes et once ne sont pas restaurés depuis
une sauvegarde. Seul un retour réellement vérifié peut être annoncé.


### Complément de lecture de maintenance2.1.32

GET /status et GET /runs des services CAB acceptent jusqu’à16Mio sous contrôle
des octets reçus avant parsing. Cette exception ciblée ne modifie ni les
limites OpenCode, ni celles des autres réponses HTTP (2Mio). Le statut complet
est vérifié sans troncature ou purge ; un dépassement conserve son diagnostic
et le journal de récupération non terminal.


## Diagnostics des décisions — source2.1.32

Les refus de décision auparavant400 vides rendent un JSON filtré avec code,
message français fixe et decision_recorded. Révision périmée, contexte,
doublon et validation inconnue sont distingués sans exposer les données du
mandat. Les gardes et succès existants restent inchangés. Le champ indique
la présence locale d’une décision, pas son application native. Procédure :
[diagnostics distribués](plugins/cab-approval-bridge/skills/approval-bridge/references/decision-http-diagnostics.md).


## Coordination des incidents CAB

Pour les opérations à effet corrigées sous CCAB, l'idempotence conserve
l'identité de la demande, de l'opération et de son reçu. La reprise utilise
les preuves disponibles, y compris après interruption ou réponse perdue.
CAB expose les actions admissibles au LLM et permet aux actions indépendantes
de progresser. Les cinq exigences et leurs scénarios sont définis dans
`corrective-incident-queue`.

Le plugin, le skill et la commande CCAB distribués depuis integrations/codex/ccab et integrations/commands portent le mandat des correctifs CAB nécessaires sous SCM avec CICD, y compris les écritures OpenSpec et l’activation requise. Le correcteur coordonne les déclarants sans imposer de nouveau chat ni redemander le mandat pour chaque correctif ou fichier. Les propriétaires des projets déclarants conservent leurs mandats et permissions ; leurs fichiers préexistants ne sont pas attribués implicitement. Livraison, activation et retour vérifié restent des preuves distinctes ; une purge globale exige sa demande explicite.


## Entrées modèle du client V2

CAB2.1.32 refuse le champ natif model.variant dans les écritures du client avant HTTP et indique model.reasoning. Les lectures natives conservent variant ; la conversion est explicite. Contrat, exemples et compatibilité : [model-policy.md](plugins/cab-approval-bridge/skills/approval-bridge/references/model-policy.md). Cette livraison source ne prouve aucune activation.


## Changement à chaud du fournisseur et du modèle

CAB2.1.32 accepte un nouveau choix explicite indépendant de l’ancienne politique ; en son absence, la session suit la PLLM. La transition conserve RUN/job/session et historique, sans réarmement. Le raccord natif des clés et la nouvelle politique restent explicitement coordonnés, sans fermeture d’OpenCode ni copie de secret dans CAB. Procédure, limites et reprise : [hot-model-switch.md](plugins/cab-approval-bridge/skills/approval-bridge/references/hot-model-switch.md). Après SCM réussi, CABU puis information des sessions sur activation vérifiée sont obligatoires ; aucune application implicite aux jobs réels.


## Continuité historique après raccord

CAB2.1.32 corrige l’entrée CLI par lien et distingue adoption du modèle et continuité historique. Une preuve native texte seul sous deny dans la session existante est requise avant reprise ; la sonde fraîche ne suffit pas. La limite Responses inter-comptes2.2.0 est explicitée sans réparation fictive, purge ou mise à niveau implicite. Voir [account-bound-history.md](plugins/cab-approval-bridge/skills/approval-bridge/references/account-bound-history.md).


### Projection portable du contexte — CAB2.1.32

Le module context-portability distribué prépare un hook natif ciblé sur session, modèle, connexion opaque et anciens messages. Après transition PLLM/compte, les anciens raisonnements et métadonnées fournisseur ne sont plus renvoyés ; historique enregistré, textes et contrats d’outils restent préservés. Le banc exact2.2.0 qualifie chargement à chaud, même modèle/SID/PID et isolation du pair. L’application réelle exige la frontière du propriétaire et un échange historique sans outil avant prévol CAB et reprise ; voir portable-context.md du skill. Aucune clé, nouvelle session ou bascule de politique n’est déduite de CABU. Si le PID préparé a changé, le plugin se rattache au PID courant uniquement après preuve ESRCH que l’ancien processus est arrêté ; un PID vivant ou un contrôle indéterminé bloque. Les règles session/modèle/connexion/messages restent inchangées.


### Empreinte des arguments avant once — CAB2.1.32

Les nouveaux mandats write/edit portent tool_input_sha256, lié au retry et à la décision. Le client dérive la preuve depuis le call natif vérifié ; le contrôleur bloque une divergence avant once, sans reconstruire de décision ni effacer une preuve. Les historiques sans champ restent compatibles et non protégés par cette extension ; le contrôle du fichier après effet reste nécessaire. Procédure : native-input-guard.md du skill. Source, CABU et adoption des nouveaux mandats sont distincts.


### Diagnostic readiness vide — CAB2.1.32

Le client reconnaît la seule omission native input dans l’unique broker_readiness({}) littéral achevé et non tronqué, sans erreur. Provenance et empreinte brute restent intactes ; autres outils, formes ambiguës, arguments non vides ou divergents restent bloquants. Aucune décision ou permission n’est déduite de ce diagnostic ; voir empty-readiness-input.md du skill.


### Admission observée — CAB2.1.32

Le statut du RUN expose BUSY/STABLE et le GET ciblé /runs/<run>/decision/<request>/admission distingue propriétaire, validation et décision locale. Les refus de transition restent inchangés dans leur statut et effet ; les diagnostics rendent l’état explicite. STABLE n’est ni réservation ni autorisation ; chaque POST réexamine toutes les gardes. Procédure : admission-state.md du skill.


Les longs mandats Bash peuvent utiliser le [transport scellé](plugins/cab-approval-bridge/skills/approval-bridge/references/exact-shell-carrier.md) : corps UTF-8 revu conservé par CAB, invocation courte transmise par le modèle, SHA256 vérifié avant exécution. La décision porte aussi sur le corps ; accès et permission native `once` restent obligatoires. Le staging ne donne aucune autorisation.


CAB 2.1.32 fournit GET /monitor/runs, projection de navigation bornée sans historique, pour préserver le plafond de collecte de 2 Mio. Les helpers explicites nativeCodingMandate et diagnoseCodingTurn distinguent outils natifs, erreur fournisseur et entrée divergente sans autorisation ou relance. Le protocole de reprise exige effets réconciliés, choix LLM explicite conservé et conducteur de tests complet avec preuves réelles ; voir la référence native-coding-recovery du plugin.


CAB 2.1.32 applique immédiatement la vue confirmée après archivage, suppression ou restauration dans le moniteur, même en mode Manuel. Une lecture antérieure retardée ne rétablit plus l’ancienne vue. Les lignes RUN sont bleues pour BLOCKED, vertes pour DONE et orange pour STOPPED ; WAITING reste jaune et la sélection distincte. Le rangement reste privé au moniteur et ses gardes restent inchangées.


CAB 2.1.32 attend les transitions MCP pending dans le budget existant sans réémettre connect/disconnect. MCP_RECOVERY_REQUIRED conserve le reçu nonterminal ; une récupération explicite --recover-mcp <transactionId> peut autoriser un unique rechargement global des locations sous frontière contrôlée, sans arrêter OpenCode. PID/location/sessions, artefacts et readiness sont vérifiés, sans rejouer les mandats ou permissions ; voir la référence mcp-pending-recovery du plugin.


CAB2.1.32 partage le prédicat de permissions natives entre client et contrôleur. Le client inspecte la politique en lecture seule et contrôle requiredNativeAsk avant l’envoi des nouveaux prévols/mandats permissionnés. Une revue peut conserver deny ; sa sortie demande un changement minimal explicite et audité du propriétaire, sans restauration automatique par CABU. Les gardes serveur et les prompts de revue historiques restent préservés.


CAB2.1.32 ferme les imports relatifs statiquement déclarés selon leurs destinations réelles, et inclut permission-policy dans le groupe du moniteur. Une dépendance seulement présente dans un autre groupe est refusée avant coupure ; les contrôles de permissions restent ceux du correctif29.


Les reprises2.2.39 réutilisent les revues closes dans un historique long et
permettent le retrait propriétaire avant toute émission native. Elles ne
fabriquent ni permission, reçu once ou NO_EFFECT ; voir autonomous-recovery.
La responsabilité du contrôleur pour la chaîne accès/intention/once/ACK est
explicite. Les ports historiques non prouvés restent protégés pendant une
continuation disjointe ; aucune dépendance n’est ajoutée.

La corrélation2.2.39 distingue l’input d’un appel MCP terminé et la réussite
métier de son wrapper. Elle conserve NOT_ADMITTED terminal et les gardes
indépendantes de décision/accès/once. La procédure canonique à payload
littéral est détaillée dans technical-native ; aucune dépendance nouvelle.


## Changement de session de pilotage — CAB 2.2.39

Une API distincte `/runs/<run>/session-handoff` change le SID courant sans
transférer les anciennes autorisations ni libérer les protections historiques.
Frontière native double, checkpoint lié, reçu durable et réparation avant
admission ; les événements historiques restent observés. Le transfert ordinaire
reste strict. Procédure, préconditions et absence de downgrade après usage :
[session-handoff](plugins/cab-approval-bridge/skills/approval-bridge/references/session-handoff.md).
Publication/CABU et utilisation métier restent des preuves séparées.


## Retrait autonome d’une unité approuvée — CAB 2.2.39

Le skill, l’index et la commande dirigent le propriétaire vers la procédure
[APPROVED avec accès HELD](plugins/cab-approval-bridge/skills/approval-bridge/references/approved-held-retirement.md).
Après revue de frontière, l’accès d’une unité PREPARED jamais émise se clôture
par la route existante locks/release avec RECONCILED. La décision APPROVED
reste historique ; aucune once ou absence d’effet n’est fabriquée. Cette
clarification distribuée ne change ni les routes ni les gardes et n’exige
pas le correcteur pour une reprise déjà comprise dans le mandat. Les jetons
restent dans le traitement local privé ; publication/CABU et action métier
sont vérifiées séparément.


## Shell approuvé sans accès — CAB2.2.39

Le [parcours autonome sans accès lié](plugins/cab-approval-bridge/skills/approval-bridge/references/approved-shell-retirement.md)
complète les entrées du skill, de la commande et du triage. Un manifeste
courant et disjoint permet au propriétaire de composer acquisition puis
clôture RECONCILED avant émission native. La branche de retrait edit n’est
pas forcée pour un shell ; aucun moteur, endpoint ou garde n’est modifié.
Une protection incompatible, une base périmée ou un effet incertain reste
opposable. Distribution/CABU et résultat métier sont vérifiés séparément.


## Corrélation du préambule await search — CAB2.2.39

Le client reconnaît await optionnel dans la discovery readonly liée par const
avant un retour MCP littéral. Cette projection pendant running évite le cycle
de timeout/poll pour cette forme, sous les mêmes comparaisons et gardes.
[Contrat natif](plugins/cab-approval-bridge/skills/approval-bridge/references/technical-native.md).
La clôture des anciennes coordinations REJECTED est un périmètre distinct.


## Assertion native bornée — CAB 2.2.39

Une vérification readonly du chemin découvert peut précéder le retour MCP
littéral : même binding, items[0].path, chemin de catalogue exact et Error
littéral. [Contrat natif](plugins/cab-approval-bridge/skills/approval-bridge/references/technical-native.md).
Le code arbitraire, les gardes et les permissions restent hors de cette
projection ; l’acquisition partagée et les REJECTED historiques sont inchangés.


Le nettoyage statistique rejoint l’effacement terminal CAB après le rapport
vérifié, la clôture sûre et le nettoyage des sessions natives. Les données du
change sont supprimées, celles des pairs et les preuves métier sont conservées ;
la session métier de reprise prévue reste protégée en cas de dépendance.
Sans état CAB utilisé, le nettoyage est déclaré non applicable.

## Réconciliation après archivage
Le propriétaire d’un RUN direct WORKING utilise la commande publique
`run.reconcile_archive` pour substituer le chemin actif disparu par son archive
datée. Digest optimiste, frontière sans effet protégé et audit sont obligatoires.
SID, RUN, génération, gel natif et reçus restent conservés ; aucun test n’est rejoué.
À la reprise d’Archivage, des chemins actifs absents peuvent subsister dans le
cadrage pour la correction de l’index. CAB exige leur correspondance exacte avec
les destinations archivées cadrées et qualifie la révision courante.
La procédure détaillée est dans docs/platform-operations.md.

## Finalisation et suivi3.0.3
La finalisation CABU est commune à postinst et cab update, locale et idempotente
par profil. Elle publie les extensions CAB pour les UID configurés après validation
Web initiale, sans relancer les sessions. Les entités projets/RUN/sessions/changes
et leurs tâches sont persistantes ; étapes déclarées et tâches observées ne
constituent pas des validations. Voir docs/platform-operations.md pour les contrats.

La page /agents distingue les trois programmes et leurs transports MCP. Les
projets utilisent leur identifiant métier dans les URL, sans modifier leurs
identités internes ; voir docs/platform-operations.md pour la compatibilité.

## État des clés et des catalogues fournisseurs

La migration 0063 enregistre dans `agent_api_keys` les résultats de contrôle,
le dernier essai, la dernière réussite et la prochaine échéance. Le worker
prend chaque clé en charge sous verrou PostgreSQL. Le contrôle manuel garde
le créneau automatique prévu et un essai abandonné peut être repris après
cinq minutes. Les mesures antérieures restent associées à leur dernière
réussite lorsqu’une tentative échoue.

Le tableau utilise un instantané de `agent_catalog_projection`, que les
triggers PostgreSQL actualisent pour Electric. Le chiffrement TPM reste dans
la table privée. Dans l’édition administrative, le bouton œil appelle
`POST /administration/agent-api-keys/reveal` pour la seule clé sélectionnée.
La réponse est privée et sans cache. La route `replace` chiffre la nouvelle
valeur et efface les résultats et la prise en charge dans la même mise à jour
PostgreSQL. La fin d’un contrôle est conditionnée à sa prise en charge initiale
et ne peut donc plus réécrire les mesures de la clé remplacée.
Pour un catalogue authentifié, CAB choisit une clé valide
du fournisseur et ouvre la connexion HTTPS vers son origine sans redirection.
Une modification du domaine requiert le retrait préalable des clés liées.
La dernière tentative de catalogue conserve un horodatage et un résultat
distincts du fichier exploitable et de sa dernière réussite.

## Métadonnées publiques des projets

`projects.public_metadata` mémorise les valeurs littérales validées de
`project.env` et leur révision monotone. `project_metadata_projection` est
actualisée dans la même transaction : Electric exige REPLICA IDENTITY FULL,
cette table ne contient donc que id et public_metadata. Electric utilise
`cab` sur une interface locale. Le proxy CAB fixe la table et les
colonnes de la shape et exige l’accès au projet, comme pour la relecture.
La liste des variables est dans
la spécification system-platform ; une valeur absente ou non vérifiable est
retirée du nouvel instantané. L’inotify existant surveille la racine, avec
rattrapage toutes les 60 secondes ; la sélection déclenche une relecture
indépendante de l’affichage initial depuis la base.

La mise à jour CAB peut être demandée par le MCP cab_update ou par le bouton
permanent de /administration/update. CAB conduit seul le job durable via
cab-update.service, hors du groupe du service actualisé, et retourne OK avec
la version uniquement après vérifications Debian, READY et finalisation.
Tout client CAB actif authentifié est admis pour cette seule opération officielle,
sans liste de comptes, commande arbitraire ou sudo client. Les reçus inconnus
restent protégés et ne provoquent aucune réinstallation automatique.

SystemUpdate sérialise globalement l’effet avec active_slot unique et conserve
request_id, demandeur, cible, étapes et reçu. L’admission est idempotente ;
la lecture est réservée au demandeur ou administrateur. Le superviseur délègue
GitHub et le démarrage de l’unité à des workers séparés, sans attente réseau
sur le rendu ou les boucles métier. APT et la finalisation conservent leurs
gardes. UNKNOWN conserve sa case active ; le client reconnecte le même reçu.
Les contrôles administratifs forcés restent authentifiés et distincts du cache
24h automatique. Aucune variable de configuration ni dépendance nouvelle.

## Surveillance Git récursive

Un surveillant inotify par projet suit récursivement ses répertoires sans suivre les liens symboliques. Les modifications sont regroupées en mémoire par projet ; l’inventaire réaffecte les surveillances après déplacement et une perte d’événements déclenche une reconstruction. Les délais PostgreSQL sont appliqués à chaud. Les analyses partagent une exclusion PostgreSQL globale. L’intervalle minimal s’applique aux seules analyses automatiques ; le clic manuel le contourne. Une lecture automatique en attente est satisfaite par une mesure manuelle plus récente. Leur projection existante est transmise via Electric.

## Nettoyage avant Publication

Le profil enregistré à la création du RUN sélectionne Nettoyage en étape 10.
CAB restitue les bancs inutilisés ou couverts par deux reçus successifs, puis
les verrous dont le contenu est vérifié dans l’index de session. L’atelier
temporaire est retiré après vérification de l’inode, du propriétaire, des
terminaux et des opérations. Le reçu conserve le résultat de la restitution.
La validation agent lie la revue de l’inventaire Git filtré à son empreinte.
Un effet non résolu ou un résultat de nettoyage manquant bloque le passage.

## Git par session — CAB 3.2.16

À partir de CAB 4.0.0, les RUN de change sous GIT ou CICD enregistrent
l’identité physique de leur worktree, la branche privée et la tête
cible. Les chemins de réservation sont propres à la copie d’écriture.
Une avance de la branche cible exige un candidat requalifié. Les
preuves d’archivage désignent les chemins de départ et d’arrivée et
les empreintes vérifiées avant commit. Le rapprochement du journal
publié permet de dépasser une expiration de bail attestée sans rejeu.

Les migrations 0030 à 0036 créent git_changes, les index et réservations de
session, les effets idempotents, les liaisons MCP/RUN et les étapes de livraison.
Les références internes refs/cab/session-index et refs/cab/session-base
protègent les objets et le commit de base jusqu'au retrait contrôlé de l'index.
Une archive conserve les index encore nécessaires ; une suppression de session
ne peut pas détruire un index actif. Les états UNKNOWN conservent leur protection.

L’alignement guidé lie la décision par branche à ses révisions et à
l’empreinte des fichiers et de l’index. Le stockage privé CAB conserve les
objets Git, l’index et le contenu local vérifiés par reconstruction. Le
reçu conserve les points de reprise de la fusion et du retrait et expose
la restauration dans une copie séparée. Le succès exige la disparition du
dossier physique, du rattachement Git et de la référence.
Sur confirmation de la suppression avec purge, CAB enregistre la preuve
du retrait, l’identité et les empreintes de la sauvegarde à effacer.
La purge renomme cette seule copie dans le stockage privé avant de
l’effacer. La reprise vérifie les fichiers restants et termine la purge,
sans répéter le retrait Git.


Le parcours de compatibilité de l’API croise les références locales, les rattachements retournés
par Git et les copies enregistrées par CAB. Le reçu d’un RUN clos est réutilisé
pour le retrait lorsque son commit est intégré. Une décision de retrait de
référence sans worktree exige la révision exacte affichée, une intégration
vérifiée et l’autorité administrateur. Toute reprise relit l’état sous verrou.
Les décisions groupées lient le reçu aux empreintes des écarts observés.
Elles laissent le contenu en place et signalent toute divergence. La
restitution vérifie les preuves par chemin pour l’index et le contenu local.

La connexion MCP fournit le RUN réel ; la livraison reçoit seulement la version.
Les autorisations interprojets sont des événements administratifs persistés,
bornés aux chemins du RUN et révocables, sans identité native modifiée. Les
projections de livraison sont synchronisées par Electric. Les builds DIU utilisent
le projet courant ; leur exécution ne prouve pas une release. Un report explicite
des releases est enregistré par RUN et version. Les commits et indexations manuels
refusent les réservations concurrentes ; le global STATISTICS.md est indexé
séparément par le service statistique avant libération de son verrou PostgreSQL.

Le project_register expose delivery_producer, identité interne de publication
Git sans profil de connexion. Le collecteur calcule l'empreinte de l'objet tag
réellement envoyé, après vérification des étapes. Un ancien producteur peut
être explicitement délégué par l'administrateur pour un RUN et une version.
L'adoption d'une session antérieure à la migration 0030 est administrative,
bornée à sa liste de fichiers et enregistrée comme legacy-adoption ; elle ne
remplace jamais une capture initiale historique.

## Commit terminal — CAB 3.2.17

La table terminal_git_commits conserve un reçu unique par RUN, ses documents
figés, le parent, le commit, le tag et les résultats de chaque forge. Le moteur
modifie branche et tag dans une transaction de références locale puis les envoie
atomiquement avec leurs valeurs attendues. CLOSED ou BLOCKED attend leur
confirmation ; une incertitude protège le RUN sans rejouer l'effet.
Les rapports du change et le global sont indexés après écriture ; BLOCKERS.md
est indexé dès son observation si son attribution est non ambiguë. La clôture
bloquée conserve le change actif et le code non livré. Les nouveaux RUN adoptent
la barrière ; un ancien RUN doit être habilité explicitement.

Le module versioning impose les écritures sans préfixe v pour les versions du
projet et de release et les nouveaux tags de version. Le défaut est la version
du projet. Les lecteurs des données historiques restent compatibles et CABU
n'invente pas de préfixe dans ses recherches de release.

## Référentiels du catalogue Actions

CAB ajoute les entrées NCP et NCPP aux catalogues déjà initialisés. Il
conserve les autres lignes de l’index, leurs états locaux et les documents
divergents. Les versions DOP et DOPP distribuées suivent le même contrôle
d’empreinte que les autres révisions de prompts.

`GET /api/v1/prompts/resolve` résout une racine autorisée et un code depuis la
projection du catalogue. LIST lit les métadonnées. Une résolution de code lit
une révision active et restitue mode, version, SHA-256 et Markdown. Le CLI
`cab prompt CODE --project-root RACINE` emploie le client CAB authentifié et
accepte les alias et variantes historiques. Le champ `execution_paths`
déclare les parcours disponibles pour une procédure distribuée. Le service
de synchronisation maintient la projection indépendamment de la consultation.

La composition Actions et l’admission utilisent la même sélection des révisions.
À l’ouverture, le service insère CAB en tête des mandats, enregistre sa
révision et calcule les contrôles du profil sur le cadrage effectif.
L’empreinte d’idempotence demeure celle de la demande d’ouverture. La reprise
n’effectue aucune nouvelle résolution du catalogue.

SCM et SCMP cadrent la publication et la livraison seulement si le développeur
les autorise par demande ou par mandat applicable. La seule demande de
commit local ne couvre ni tag ni envoi. Le passage Publication sans livraison
applique le parcours local du protocole.

CAB enregistre une autorisation de consultation par projet et par identité
Codex. Le créateur Web est enregistré avec l’intention de création. Une
association attend une confirmation authentifiée du profil et l’activation
administrative. Les droits automatiques identifient l’association d’origine.
Une révocation par projet conserve sa trace et prime sur le rattrapage. Les
attributions manuelles sont indépendantes de la révocation d’une association.
Les associations et les révocations historiques sont conservées en base.
La page des réglages de DevOps → Projets présente la politique POSIX et la
licence par défaut.

Pour DOP, `project_read` et `project.state.observe`, CAB vérifie le profil actif
authentifié par son jeton et le pair Unix. Le CLI transmet le SID natif
disponible dans `CODEX_THREAD_ID`. Le MCP fournit le SID du contexte natif de
l’appel, avec contrôle du processus du connecteur. Le service vérifie que le
journal natif du compte indique la racine canonique exacte du projet demandé,
qui doit être enregistré et `READY`. Cette règle s’applique à chaque appel,
y compris aux profils déjà rattachés et aux projets historiques. Ces
opérations sont en lecture seule et indépendantes des attributions par profil.
L’initialisation de l’état, l’autorisation et l’application d’une transition,
ainsi que les droits de RUN, de modification et de livraison, conservent leurs
contrôles propres.

Les fichiers actifs sous `/var/lib/cab/prompts/` et `/var/lib/cab/mandats/`
font foi. La table `action_markdown` projette chaque document Markdown avec son
SHA-256. Les entrées des index sont projetées dans la table `actions`, avec un
type, un code et la version déclarée dans le Markdown. L’édition CAB vérifie
l’empreinte avant de publier le fichier puis actualise la base. La comparaison
d’empreintes est également périodique. Les tableaux lisent immédiatement la
projection PostgreSQL, y compris les nombres de mots et de tokens estimés.
La projection marque les compteurs à recalculer après une création ou une
révision du document. Le traitement de fond du catalogue enregistre les deux
valeurs ensemble. La forme Electric authentifiée expose l’identité, le type,
le code, la version, le statut et les deux compteurs. Les modifications
de libellé ou de périmètre sont conservées dans un commentaire Markdown en
fin de fichier. Elles priment sur l’index lors de la projection, avec la même
empreinte que le document. La version confirmée et le contenu s’écrivent
ensemble. La fiche affiche une estimation de tokens à partir de la taille UTF-8.

Le catalogue livré reprend les versions à `0.0.1`. Une migration des fichiers
existants ajuste une seule fois la déclaration de version et conserve leur
autre contenu. Chaque version suivante utilise le format numérique `x.y.z`.
Une action peut être active, inactive ou de statut `Delete`. La suppression
retire la projection du contenu et déplace le document et son entrée d’index
sous `/var/lib/cab/action-trash/`. Le lien existant lit ce document en lecture
seule. La restauration rétablit les fichiers dans le catalogue et fixe le
statut inactif. Les RUN existants conservent les révisions qui les ont cadrés.

L’API de purge exige un aperçu administrateur associé au statut Delete et
aux éléments observés. Elle retire les fichiers avant l’identité
PostgreSQL afin qu’une interruption permette de reprendre sur un nouvel
aperçu. Le verrou du catalogue sérialise la purge et les transitions.
Electric diffuse la disparition de l’entrée de corbeille.

`action_installations` conserve le reçu par mandat et UID déclaré pour
Codex Desktop et Codex CLI. Le fournisseur désinstalle le plugin et son
skill embarqué, puis CAB retire la commande dont l’empreinte est attestée.
Le worker réobserve la marketplace et les fichiers avant tout effet. Les
conflits de provenance empêchent la purge. Les mandats système protégés
utilisent l’intégration commune du paquet. Pour les autres mandats, une
déclaration associe les composants du paquet ou une marketplace privée au
compte reçoit le trio dérivé du Markdown.

La page `/administration/export` conserve les chemins relatifs dans la
destination PostgreSQL de chaque famille. L’ancienne route redirige vers
Administration. La prévisualisation lie les écritures aux familles, à chaque
document choisi, aux destinations et aux empreintes. L’API accepte une sélection
indépendante pour les prompts et les mandats. Le choix complet exporte le
référentiel de la famille et un code unique limite l’export à son Markdown. L’export des modèles utilise les
textes courants des quatre modèles distribués et les contenus initiaux de
BUILD.md, README.md et TECHNICAL.md. Le serveur applique cette liste, qui exclut
LICENSE. Les icônes produisent un lien temporaire à usage
unique. Le lanceur Debian le valide auprès de CAB par le socket Unix,
puis ouvre Nautilus dans la session utilisateur. GNOME contrôle l’accès
aux dossiers d’état protégés via GVfs.

Pour une sélection préparée dans Actions, l’appel MCP `run_begin` reçoit
`action_prompts` et les `mandates` autorisés. Il renvoie `catalog_actions`, les
révisions exactes à appliquer au cadrage. Les mandats ajoutés à un RUN issu du
catalogue sont résolus et conservés dans le même cadrage. Les mandats d’hôte
restent disponibles sur leurs parcours natifs.

CAB dérive le décompte des passages principaux attestés. Un passage dispensé compte si la décision native finale et la validation portent sur la même tentative. Si la décision finale a disparu de l’état courant, le constat initial reste utilisable lorsqu’il atteste déjà la dispense. Le profil de revalidation atteste ses dispenses dès le premier passage observé. Ces dispenses gardent leur état sans exécution dans les mesures. La table `sessions` conserve le décompte et son profil par RUN. La projection des sessions transmet les données par l’API et Electric.
CAB met à jour l’épingle du propriétaire et sa projection personnelle dans la transaction d’archivage.

## Réactualisation d’une session

La commande `run.refresh_session` vérifie chaque contrôle pour le RUN ciblé. Elle réutilise les projections CAB de progression, durée, coût et tâches. La réconciliation exige l’index du RUN clôturé, sa référence de conservation, une clôture prouvée et une livraison concordante. La commande conserve l’instantané, les écritures et le reçu.

Les résultats portent l’identité du RUN et une empreinte de leur observation. La déclaration CCAB déclenchée par le développeur conserve ces références dans le registre des incidents.

Un RUN clôturé peut afficher les tâches d’une archive attestée par un autre RUN du même projet et du même change. CAB garde la priorité à la livraison du RUN consulté et identifie la livraison et le RUN éditeur utilisés. Cette provenance ne modifie pas les preuves de validation du RUN consulté.

### Plans TED du portail

Le contrôleur conserve un journal par cible sur toute la durée de
l’opération. Le reçu associe à la même opération l’adaptateur, la source,
le Web, le runtime et le schéma. L’adaptateur PostgreSQL intégré observe
le témoin actif séparément de l’admission administrative du plan. Pour une
migration, la préparation expérimente la modification et son inverse dans
une transaction annulée. L’application et la restauration vérifient
l’empreinte attendue avant validation de la transaction réelle. Un plan mixte
sans migration déclare une migration nulle et aucune opération. Il constate
l’empreinte PostgreSQL et exige une modification du runtime. La bascule et la
restauration vérifient les empreintes sans modifier le schéma. Le statut relit
le runtime et le schéma actifs après redémarrage sans réémettre une transition
en attente.

Le lot est lu sur la source attestée du change et enregistré dans la table PostgreSQL des sessions avec une clé par RUN. La projection nullable des sessions fournit le même champ aux API d’archives et d’épingles ainsi qu’aux formes Electric.

### Reprise Git après commit sous NV

La projection du worktree utilise le même filtre des rapports que la
publication. L’admission post-commit sous NV vérifie le reçu d’interruption,
les effets distants vierges, la révision qualifiée et les dispenses de version.
L’aperçu capture les références distantes, y compris les empreintes des tags.
La reprise réutilise le worker post-commit du même reçu après contrôle sous
verrou de l’empreinte attendue.

### Reprise d’une livraison CICD après commit

Le même reçu peut reprendre après un interblocage PostgreSQL attesté
si le commit, le tag, la version du projet et les références distantes
concordent. Une réservation aval, même libérée, indique un dispatch
et suspend ce parcours de reprise.

### Rapports d’une clôture bloquée dans un worktree

CAB résout le change actif et ses rapports par l’identité du worktree
privé du RUN. Il conserve le chemin relatif, l’identité et les empreintes
dans le reçu de clôture. L’écriture sous l’identité du projet vérifie ses
préimages et conserve les rapports existants. La clôture privée ne publie
aucun rapport ni commit dans le dépôt canonique.

### Reprise après une réconciliation déjà attestée

CAB rapproche le reçu d’avance du même RUN avec les observations des baux
expirés, la tête Git et les préimages. Les chemins expirés doivent également
être inchangés entre les deux bases. CAB refuse le parcours général avant une
nouvelle avance si le passage requiert déjà le parcours de reprise dédié.

### Reprise de la rétention Debian GitHub

Le parcours administratif distingue une release absente d’une release déjà
confirmée dont la rétention a échoué. Sur le même reçu, CAB vérifie les
références, les paquets et l’inventaire. La reprise n’émet que les suppressions
du différentiel vérifié et conserve la preuve d’origine avant de poursuivre
les contrôles de livraison en attente.

### Réconciliation des écritures expirées dans un worktree

Avant qualification, CAB peut réadmettre les réservations expirées d’un
worktree dont la branche de destination a avancé. Il conserve les préimages
privées et les états de l’index. Pour un chemin modifié des deux côtés, CAB
exige un aperçu de fusion automatique et une entrée d’index commun
concordante. Le reçu de reprise lie l’empreinte de fusion et la relecture
des réservations. Le passage de qualification applique ensuite la fusion
et vérifie les sources résultantes.

### Reprise des écritures expirées avant qualification

CAB peut réadmettre les réservations d’un worktree privé lorsque la
branche commune a avancé avec des modifications compatibles. Sur les
chemins communs, le reçu lie l’empreinte de la fusion calculée sur la base
et les préimages attestées. CAB refait cet aperçu avant la réacquisition
des baux et qualifie les sources intégrées au passage habituel.

## Activation des forges distantes

Le réglage littéral REMOTE_<FORGE>_ENABLED est enregistré par l’éditeur
et pris en compte par la lecture opérationnelle de project.env. La
projection PostgreSQL et Electric expose l’état effectif, et l’éditeur
administrateur conserve les paramètres détaillés. Le contrôle Git et
les clients HTTP vérifient l’état courant avant un accès distant. Le
contrôle de révision protège l’édition et l’identité de plan inclut
la génération d’activation après chaque changement de réglage.

## Édition des catalogues de paquets DevOps

Les routes d’édition administrateur verrouillent l’entrée PostgreSQL et
comparent la révision de ses métadonnées. Les relevés et reçus restent dans le
même document JSON. APT revalide les provenances modifiées et relance le
relevé des versions candidates. GitHub vérifie la release compatible avant
de publier la configuration de la ligne. Flatpak conserve sa référence
système stable lors d’un changement de libellé.

## Catalogue Flatpak DevOps

La table `devops_flatpak_packages` contient les applications gérées, leurs
dernières observations locale et Flathub et leurs reçus. L'API administrateur
d'inscription vérifie la référence stable avant de créer l'entrée unique
du catalogue. L'installation est confirmée séparément. Le worker Flatpak
compare les révisions d'une référence système stable et conserve les derniers
résultats valides en cas d'échec. CAB observe le paquet Debian et le remote
système Flathub pour afficher la disponibilité du moteur. L’activation
combine un plan APT avec les recommandations et les intégrations détectées,
puis assure Flathub système. Le retrait APT conserve les applications,
leurs données et les remotes. L’origine d’une nouvelle entrée est vérifiée
sur le remote sélectionné. Les entrées historiques utilisent Flathub.
Le moteur APT conserve les reçus de configuration et la dernière observation
des dépôts système. L'administration confirme l'intention à la révision
affichée. Une opération interrompue reste protégée et peut être réconciliée
par observation de l'état attendu.

## Catalogue APT DevOps

La table `devops_apt_catalog` conserve le catalogue, ses observations et les
reçus APT. Les index locaux rattachent les versions candidates à leur
source. Le worker compare le plan confirmé à la simulation courante, contrôle
les actions au passage APT vers dpkg et relève ensuite l’état installé.
L'installation suit les recommandations APT. La désinstallation limite le
plan aux paquets retirables et vérifie l’usage partagé des liens.

Avant une mutation de paquets, le reçu enregistre les versions et retraits
attendus du plan confirmé. Pour réconcilier un reçu indéterminé, le worker
vérifie ces postconditions sous les verrous APT et dpkg, après un audit dpkg
sans anomalie. La réconciliation conserve le reçu et ne rejoue pas le plan.
Elle n’attribue pas à CAB l’installation des liens uniquement observés.
Les reçus sans postconditions vérifiables restent protégés.

Le worker distinct relève les sources `.list` et Deb822, préconfigure les
modèles DIU et utilise un trousseau dédié lors d'un ajout. Un index signé
est validé dans un état isolé avant la mise en service d’une déclaration.
Les opérations APT exigeant une confirmation ne sont pas déclenchées par
la migration du catalogue.

Le relevé des catalogues complète les composants Docker et NVIDIA du catalogue
APT ainsi que les entrées Dive et Docker Compose du catalogue GitHub. Les
entrées déjà configurées priment. Le lien Debian `uidmap` est complété sur
la fiche Docker CE du dépôt Docker si nécessaire. Pour les deux archives
Linux de Dive v0.13.1, CAB utilise les sommes du manifeste officiel si
l’API GitHub ne fournit pas de digest. Le contrôle avant installation reste
obligatoire.

Le gestionnaire GitHub publie les liens Compose sans remplacer un chemin
tiers. Un échec du contrôle de version rétablit le lien courant précédent
et retire les seuls liens créés pendant l’opération.
