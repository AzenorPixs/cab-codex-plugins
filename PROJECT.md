# PROJECT.md — Codex Approval Bridge (CAB)

Version : 4.28.11

## Parcours du projet

Le parcours d’un projet va de l’intention jusqu’au retrait. Le protocole CAB
définit les jalons et leurs preuves. CAB initialise automatiquement
`PROJECT_STATE` quand les preuves corroborent un seul état. Le diagnostic
explique les cas indéterminés et le parcours de proposition motivée reste
disponible. Les diagnostics réévaluent le jalon même si la variable
existe. Une transition exige des preuves concordantes et une autorisation
liée au projet et à la révision. CAB calcule les progressions prouvées et
préserve le dernier jalon inscrit dans `project.env` contre les rétrogradations
automatiques.
Le catalogue Actions expose la formalisation de l’intention, la spécification
initiale, ses compléments et la première déclaration des changes. DOP et DOPP
orientent ces travaux à partir de l’état corroboré du projet.

## Catalogue OpenSpec des projets

La page Changes expose les changes ouverts et archivés du projet autorisé.
Les déclarations OpenSpec locales font foi. CAB en projette les données utiles
dans PostgreSQL pour la consultation et les mises à jour Electric.
La fiche d’un change présente ses données propres et relie les sessions associées.
Chaque compte peut épingler une source du catalogue et la retrouver dans
Épinglés. Une archive identifiée par un déplacement attesté conserve l’épingle.

## Suppression de projet

Dans le bloc Configuration, un administrateur peut confirmer la purge
définitive des données CAB d’un projet, dont ses changes, sessions et RUN.
Une case distincte commande l’effacement récursif de son dossier. Une seconde
fenêtre présente les effets avant leur confirmation. CAB protège les
opérations actives et les données des autres projets.

## Réservations de ressources

Chaque tentative d’étape d’un nouveau RUN de codage réserve avant travail
les fichiers à écrire et les ressources exclusives. La lecture des sources
reste libre. CAB restitue les baux en fin de passage et au scellement de
l’étape 12 sans notification. Un effet indéterminé ou un nettoyage manquant
retient sa protection. Les anciens profils suivent leur cycle enregistré.
La page Projet [Réservations](http://127.0.0.1:8790/projects/reservations)
affiche les baux actifs via Electric, renouvelables à 240 secondes.

Le Travail En Direct porte sur le déploiement actif de l’hôte. CAB relie
le consommateur réel, sa révision et les reçus d’essai au RUN. Une fois la
révision acceptée, CAB reporte les seuls fichiers vérifiés dans la racine
d’écriture du projet.

Les worktrees et les candidats de paquet servent aux qualifications isolées.
Les RUN historiques gardent le parcours enregistré lors de leur admission.

Le centre de notifications de la top barre remplace le journal de livraison du
bloc Git. PostgreSQL conserve les messages et questions ; Electric actualise la
cloche. L'expéditeur est le projet concerné, ou CAB pour les messages globaux.
Les messages sont consommés à la lecture, les questions restent jusqu'à réponse.
La fenêtre garde une taille constante et fait défiler les contenus longs.
**Effacer les messages** purge les messages de tous les projets et de CAB.

## Plateforme CAB 3.2.8

La page Agents présente un catalogue latéral issu de PostgreSQL ; les états des agents et de leurs connexions restent des observations courantes.

Le contrôle MCP utilise d'abord l'API native de l'instance réellement raccordée,
avec reçu durable et blocage des effets indécis. Codex CLI a un profil distinct ;
les versions CLI GitHub et Desktop ChatGPT/APT sont séparées. CAB utilise les
accès OS effectifs pour ses propres ressources. La politique enregistrée
dans DevOps → Projets maintient les droits et propriétaires des
racines explicitement configurées pour les outils et les projets.
Voir docs/platform-operations.md pour la première adoption des sockets.

La finalisation expose ses actions manquantes et permet au codeur de corriger
en autonomie le seul argv d'un contrôle récupérable. Versions et échecs restent
conservés ; la clôture exige une preuve nouvelle, avec critères et revue protégés.

CAB porte désormais le cycle statistique complet : STATISTICS.md locaux maîtres,
PG projection et historique, catalogue de tous les changes, inotify et rattrapage
aléatoire12–24h. Rapports individuels/globaux générés par le service, sans LLM ni
verrou fichier. Contrat et champs : docs/sgs-schema.md. Les descriptions2.x des
moteurs SGS autonomes ci-dessous sont historiques et ne sont plus applicables.


Les statistiques du change utilisent des périodes début/fin par RUN/SID : un
contexte actif par SID, bascule autonome, agrégation multi-RUN/multi-sessions
sans totaux partagés. Couverture incomplète : N/A, pas de rétroactivité. Parcours
et limites dans docs/platform-operations.md et docs/sgs-schema.md.


CAB est livré comme paquet Debian : un service système root `cab.service`,
PostgreSQL indépendant, autorité métier Django et API OpenAPI `/api/v1`.
Le Web TanStack sur 8790 utilise Electric pour le suivi temps réel autorisé.
Les clients MCP/CLI et les plugins minimes partagent le moteur du paquet.

CAB déclare officiellement la compatibilité avec PostgreSQL 17 et PostgreSQL 18,
respectivement pour Debian Trixie et Debian Forky. La version PostgreSQL de
référence est conservée dans la configuration CAB sous `/etc/cab`, indépendamment
de DIU. La qualification et les preuves de migration entre versions majeures
restent distinctes de cette déclaration de compatibilité.

Les sessions pilotées sont autonomes après cadrage : choix tranchés avant
codage, réalisation/tests/coordination par le codeur, quatre exceptions et revue
finale par le parent. Les sessions directes utilisent les briques utiles sans
orchestrateur fictif. SID/RUN et preuves sont conservés, sans rejeu d’effet.

Une installation neuve attend la validation du premier parcours Web ; elle
n’initialise aucune base CAB ni collecte avant ce parcours. Les fichiers privés
système et profils SSH suivent leurs permissions propres, hors des règles de
mode des projets. Les descriptions 2.x ci-dessous sont historiques ; le contrat
OpenSpec `system-platform` porte la plateforme 3.0.0.

Les nouveaux fichiers et répertoires CAB utilisent le mode 0770. Les anciens
modes restent utilisables lorsque les droits effectifs et les invariants du
protocole le permettent ; CAB ne doit pas imposer une normalisation préalable.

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



La réconciliation d’une annulation native accepte certains refus ultérieurs uniquement sur preuves complètes et frontière sans effet ; les autres appels restent bloquants.

Les reçus d’atelier acceptent le groupe DevOps vérifié en 0770/2770, sans droit pour les autres comptes ; les anciens reçus privés restent lisibles.
CAB fournit l’adaptateur technique `cab-session-coordination-1` pour les
sessions directes et pilotées ; le contrat métier reste dans le projet prompts.

La coordination des dépendances entre sessions de CAB 2.5.0 est définie par
`coordinate-project-coding-sessions` ; le transport a été qualifié sur un serveur
Codex isolé. La liaison SGS vérifie les identités déclarées mais n'authentifie
pas cryptographiquement les processus d'un même compte ; l'activation reste distincte.

Avant un blocage d’environnement, le codeur et l’orchestrateur examinent les bancs de test pertinents autorisés et conservent la portée des preuves ; voir la référence autonomie et ateliers du contrat distribué.

La projection d’un nettoyage réutilise ses calculs pour limiter la durée d’indisponibilité des briques.

Les événements des approbations conservées restent associés au journal ; les événements reconstruits depuis le magasin sont identifiés comme tels.

Le nettoyage ciblé d’un change clos peut retirer sa copie SGS sans supprimer le rapport métier du projet ni réimporter les anciens relevés.

Les RUN directs sont observés par une lecture SGS limitée à leurs identités et bornes, sans recalcul des événements statistiques à chaque rafraîchissement.

Le Web Monitor associe les RUN pilotés aux sessions CAB directes enregistrées dans SGS pour le même projet. Une source SGS indisponible ne masque pas les RUN pilotés ; les identités et les modes restent distincts.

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

Complément2.4.3 : le nettoyage sépare autorisation immuable, portée effective
attestée et fichiers candidats privés, afin de conserver reprise et preuve
d’absence sur les historiques volumineux sans embarquer leurs payloads dans
le reçu de contrôle.

Complément2.4.2 : les listes d’identifiants de migration/transfert héritées
sont nettoyées dans le scope exact. Une préparation interrompue avant projection
peut recapturer les services restaurés sans nouvelle transaction ni rollback.

Correctif2.4.1 : les reçus d’effacement propriétaires volumineux sont repris
dans la même transaction, avec signature et scope inchangés, vérification
exhaustive des références et conservation des pairs. Les dossiers et processus
OpenCode ne deviennent pas globalement en lecture seule par cette correction.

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

Le contrat initial plaçait les ateliers sous `.cab-tests/<change>/<RUN>/`
à la racine du projet. Le service courant attribue les nouveaux ateliers
sous `/tmp/cab/<projet>/.cab-tests/<change>/<RUN>/`. Toutes les écritures des
tests passent par cet atelier, y compris les résultats des tests TED. Le
codeur peut y créer, modifier et copier des fichiers du change
sans autorisation supplémentaire ; il ne touche pas aux ateliers des pairs.
Dans le profil Nettoyage, CAB retire l’atelier propre au passage 10. Les liens
symboliques ne doivent pas permettre de sortir de cet espace.
RCAM et RCAMP passent aussi par ce nettoyage pour la revalidation d’une
archive, en conservant ses décisions et ses tâches historiques.

CAB direct est un opt-in explicite (« utiliser CAB en mode direct ») : une
session Codex réelle alimente SGS et apparaît dans le Web Monitor, sans
inventer de session OpenCode ni d’orchestrateur. Sa présence dans un dépôt
ne déclenche aucun RUN ni pilotage implicite.

## Responsabilités de la cible

Le contrôleur conserve l’autorité métier et les décisions du pilotage ; le
broker transporte les demandes et agit sous son propre UID ; le superviseur
observe. SGS possède les statistiques ; CCAB possède les incidents utiles à
leur traitement. Les autres briques conservent uniquement les données métier
nécessaires jusqu’au nettoyage du change. Une indisponibilité statistique ne
bloque pas le codage : une outbox durable conserve les événements non acquittés.
Les rapports durables permettent de reconstruire l’historique après purge du
runtime, sans conserver un RUN artificiel pour les statistiques.

## Références héritées et compatibilité antérieure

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

Les signalements CAB suivent le [triage canonique](plugins/cab-approval-bridge/skills/approval-bridge/references/incident-triage.md).
Les ambiguïtés établies complètent la documentation sous SCM ;la qualification
ne crée aucune autorisation métier et conserve les protections légitimes.

Les états privés CAB2.2.39 résident dans le profil d’exécution hors projet.
Les fichiers projet conservent leurs modes compatibles ; CABU vérifie et migre les identités,
décisions et once, sans modifier les droits des fichiers projet existants. Le premier reçu
de migration est distingué du transfert certifié ordinaire.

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


## 1. Objet

Version de référence des briques CAB : `2.3.2`.

CAB 2.3.2 communique uniquement avec OpenCode V2 par HTTP Basic Auth et les
routes `/api`. Le nom Basic Auth V2 est `opencode`, le serveur reçoit le mot de
passe via `OPENCODE_PASSWORD`, et CAB le lit depuis un fichier local privé
transmis aux services par systemd credentials. OpenCode 1.x est refusé ; aucune
route V1 n'est utilisée comme repli.

La maintenance conserve les propriétaires réels des artefacts et des processus, qui peuvent être distincts lorsqu'ils sont explicitement prouvés. Une demande orpheline du job courant en pause ne peut être reconstruite que pour son rejet après exclusion native de tout effet ; cette réconciliation n'autorise aucune exécution.

Codex Approval Bridge, abrégé **CAB**, est un projet autonome de liaison, de validation et de supervision entre **OpenCode** et **Codex**.

CAB permet à OpenCode de soumettre à Codex des demandes de validation explicites pendant une session de travail, puis de recevoir une décision corrélée. Le pont transporte, persiste et supervise ces échanges sans décider à la place de Codex et sans modifier le projet piloté.

## 2. Finalité

CAB vise un pilotage OpenCode–Codex explicite, observable, traçable, persistant, résilient aux interruptions, contrôlable et indépendant du projet suivi.

CAB est une infrastructure de coordination. Il n'est ni un agent de codage, ni un moteur de décision autonome, ni une source de vérité fonctionnelle du projet piloté.

## 3. Principes architecturaux

CAB 1.10.7 réserve durablement chaque change et son intention, puis protège les opérations par des accès temporaires aux ressources partagées. Les lectures compatibles coexistent ; une écriture attend les seuls accès recouvrants. Les ensembles sont attribués atomiquement, avec reprise durable et révisions ciblées. Une exclusivité de fichier prouvée évite un verrou partagé supplémentaire.

Validation, synchronisation, archivage, publication et rapport protègent leurs périmètres réels sans demander la stabilité de tous les RUN. Le gel global est réservé à la réconciliation commune, la maintenance partagée, la pause globale ou l'arrêt global explicites. Les décisions unitaires, ask/once, preuves et gates sont conservés. Le contrat détaillé est dans `plugins/cab-approval-bridge/skills/approval-bridge/SKILL.md` et son index `references/protocol-index.md` et OpenSpec.

Le contrôleur persiste la décision terminale avant une réponse native. Après
redémarrage, il ne restaure une approbation qu’à partir de la demande et de la
réponse natives terminées, corrélées aux mêmes identifiants et empreintes. Il
continue le même `once` uniquement lorsque deux observations confirment la
permission exacte encore pendante, son callID et l’outil `running` non exécuté.
Quand la permission a disparu, un journal natif durable complet et corrélé peut
prouver une réussite terminale sans rejeu ; une erreur ambiguë, un événement
absent ou un watermark incomplet maintient `UNKNOWN` et l’accès protégé. Le
journal ne prouve pas les réponses de permission. Aucun timeout ne clôt l’effet.
Les RUN et opérations compatibles sans recouvrement continuent selon leurs
règles d’accès.

Au redémarrage, le registre conserve les leases actifs même si plusieurs
accès se recouvrent ou appartiennent au même RUN. Chaque accès restauré reste
protégé contre une nouvelle permission `once`; les nouveaux conflits attendent
et les opérations disjointes continuent. Aucun accès n’est supprimé ou fusionné
pour contourner une frontière de réconciliation.

Si la notification locale a échoué après un rejet natif, le contrôleur peut
clôturer uniquement la validation déjà enregistrée dont deux lectures
identiques confirment la chaîne exacte demande, rejet `CGPT`, puis statut
terminal `REJECTED`. La session doit être inactive, sans permission ni accès.
Le registre conserve atomiquement le rejet, l’empreinte du transcript et
`CANCELLED`, puis restaure ce même reçu après redémarrage. Une divergence reste
indécise ; cette reprise n’émet aucun appel natif, accès ou `once`.

Après un `ROLLBACK_FAILED` dû au démarrage du contrôleur, CABU peut reprendre
en avant le reçu exact si le paquet publié est au moins aussi récent, les
identités OpenCode et empreintes installées sont vérifiées et la transition
MCP est terminale. Il conserve l’ancien reçu et ses sauvegardes, lie une
nouvelle transaction au reçu d’échec et ne recharge pas globalement OpenCode.
Les extensions d’empreinte de rejet sont normalisées vers des champs du
registre déjà compris par la version immédiatement antérieure.

Lorsqu’un wrapper Code Mode `execute` transporte `request_validation`, CAB peut
admettre la demande quand l’appel natif unique exact est visible dans ses
métadonnées, qu’il soit en cours ou terminé. Dans un wrapper terminé non exécuté,
le client lie un identifiant variable uniquement au champ `requestId` depuis
l’input du call natif unique ; tous les autres champs restent littéraux et
doivent correspondre. Cette corrélation n’émet aucune décision ou permission ;
un accès restauré sur une ressource disjointe reste protégé et les accès
recouvrants attendent leur propre acquisition.

Les statistiques intégrées distinguent réservations, activité native observée, contention et exceptions. Des fenêtres 24 h/7 j/30 j et des imports filtrés permettent de consulter l'audit arrêté sans réactiver son job ni additionner des sources recouvrantes.

### 3.1 Séparation des responsabilités

1. **OpenCode** réalise le travail et émet les demandes de validation.
2. **Le broker CAB** transporte, corrèle, persiste et restitue les validations.
3. **Le contrôleur Codex** sollicite Codex et conserve la décision destinée au broker.
4. **La supervision CAB** observe l'ensemble et expose un état synthétique.
5. **CAB Monitor** agrège les observations et fournit leur affichage web indépendant.

### 3.2 Broker neutre

Le broker peut recevoir, corréler, persister, notifier, récupérer une décision, la restituer et effectuer des remédiations techniques explicitement autorisées.

Il ne doit jamais décider à la place de Codex, transformer une absence de réponse en approbation, modifier le projet OpenCode ou lancer un travail de développement.

### 3.3 Orchestrateur validateur

Codex est l’orchestrateur de la session de codage persistante. Il la pilote du
démarrage jusqu’à son état terminal : il confie les mandats, examine leurs
résultats, décide de la poursuite, de la correction, du refus ou de la
suspension, puis prononce la clôture.

Toute opération nécessitant une permission OpenCode est un mandat unitaire
soumis à sa décision explicite et corrélée : édition, commande Bash ou système,
commande OpenSpec, test à effet de bord, correction ou archivage OpenSpec.
L’agent de codage exécute les mandats approuvés sans décider lui-même de leur
validité ni d’un élargissement de périmètre. Un archivage OpenSpec reste un
mandat distinct, décidé seulement après vérification des critères d’acceptation,
des validations et de la cohérence finale.

Le suivi consomme les événements SSE en temps réel, avec curseur durable et
attente HTTP de décision bornée ; un repli technique progressif couvre la perte
du flux. Aucun tour LLM de polling à cadence fixe n'est imposé. La collecte
statistique native conserve sa couverture et N/A pour les mesures absentes ;
les sondes initiale/finale restent vérifiables sans réveils LLM périodiques.

La fraîcheur PLLM de huit heures reste contrôlée au démarrage initial ; le
choix du RUN est conservé, sans benchmark ni réessai automatique en cas
d’absence de politique admissible.

## 4. Architecture fonctionnelle

```text
OpenCode unique : sessions A, B, … — un RUN par session
   │ MCP stdio commun
   ▼
Broker CAB unique — corrélation et readiness par RUN
   │ HTTP local
   ▼
Contrôleur unique ──► contextes A, B, … ──► Codex / Codex App Server
   │
   └── Registre : changes exclusifs, accès atomiques et gels exceptionnels

OpenCode ── SSE HTTP commun ──► superviseur unique ──► suivi par RUN

Contrôleur + superviseur + OpenCode ── observations ──► CAB Monitor ──► navigateur local
```

Le transport entre OpenCode et le broker est exclusivement **MCP stdio local**. Le broker n'expose pas de serveur MCP réseau.

### 4.1 Architecture technique détaillée

Cette vue détaille le profil concurrent CAB 1.10.7 : un processus OpenCode,
un broker MCP stdio, un contrôleur et un superviseur communs, avec des
contextes isolés par RUN. A et B illustrent deux sessions ; le même modèle
s'applique aux autres RUN admis. Les contextes et la barrière sont des
éléments internes, pas des services supplémentaires.

```mermaid
flowchart TB
    D["Développeur"]
    C["Codex — orchestrateur / validateur<br/>Pilotage et décisions corrélés par RUN"]

    subgraph OC["Un processus OpenCode — répertoire commun"]
        subgraph RUN1["Session A — RUN A — change réservé A"]
            O1["Agent de codage A"]
            P1["Permission native A<br/>une opération : once"]
            X1["Exécution A<br/>rapport et preuves"]
            O1 -->|"Demande de permission"| P1
            P1 -->|"Autorisation unique"| X1
            X1 -->|"Résultat"| O1
        end
        subgraph RUN2["Session B — RUN B — change réservé B"]
            O2["Agent de codage B"]
            P2["Permission native B<br/>une opération : once"]
            X2["Exécution B<br/>rapport et preuves"]
            O2 -->|"Demande de permission"| P2
            P2 -->|"Autorisation unique"| X2
            X2 -->|"Résultat"| O2
        end
        M["Connexion MCP stdio commune<br/>demandes identifiées par RUN et session"]
        F["Flux SSE commun<br/>événements natifs par session"]
        O1 <--> M
        O2 <--> M
        O1 -.-> F
        O2 -.-> F
    end

    subgraph CAB["Infrastructure CAB 1.10.7 partagée"]
        B["Un broker MCP local<br/>corrélation et readiness par RUN / session"]
        E[("Approbations persistantes<br/>journal et intégrité")]
        subgraph CTRL["Un contrôleur Codex — API HTTP locale"]
            T["Routage et contrôle d'identité<br/>session, répertoire, RUN, change, génération"]
            R[("Registre durable<br/>changes exclusifs, portées, accès et révisions<br/>écriture atomique et verrou flock")]
            I["Coordination par ressource<br/>lectures compatibles, écriture exclusive<br/>publication ciblée ; gel global exceptionnel"]
            T1["Contexte RUN A<br/>décisions, mandats, gate, récupération"]
            T2["Contexte RUN B<br/>décisions, mandats, gate, récupération"]
            T <-->|"Réserver, étendre, vérifier, libérer"| R
            R <-->|"Propriétaire et version de référence"| I
            T <-->|"Routes /runs/A/..."| T1
            T <-->|"Routes /runs/B/..."| T2
        end
        subgraph SUP["Un superviseur durable"]
            S["Répartition des événements SSE"]
            S1["Suivi et reprise RUN A"]
            S2["Suivi et reprise RUN B"]
            S --> S1
            S --> S2
        end
        J1[("États persistants RUN A<br/>job, jalons, gate et supervision")]
        J2[("États persistants RUN B<br/>job, jalons, gate et supervision")]
        WM["CAB Monitor indépendant<br/>observation et statistiques"]
        B <-->|"Persistance"| E
        B <-->|"HTTP : demande et décision corrélées"| T
        T1 <-->|"Persistance"| J1
        T2 <-->|"Persistance"| J2
        S1 <-->|"Persistance"| J1
        S2 <-->|"Persistance"| J2
        S1 <-->|"HTTP : statut, progression, gate"| T
        S2 <-->|"HTTP : statut, progression, gate"| T
    end

    A["Codex App Server — mode automatique<br/>validation isolée et corrélée par RUN"]
    W[("Répertoire de projet partagé<br/>opérations couvertes par leurs accès compatibles")]

    WB["Navigateur local — interface dynamique"]
    T -->|"HTTP + SSE filtrés"| WM
    S -->|"Statut public HTTP"| WM
    OC -->|"Santé et activité HTTP"| WM
    WM -->|"Page web + SSE"| WB
    WB -.->|"Purge statistique confirmée"| WM
    WM -.->|"Maintenance des seuls historiques statistiques"| T

    D -->|"Objectifs, périmètres et validations"| C
    C <-->|"HTTP : registre et pilotage par RUN"| T
    C -->|"Mode manuel par défaut : décision explicite"| T
    M <-->|"MCP stdio local"| B
    F -.->|"SSE HTTP direct"| T
    F -.->|"SSE HTTP direct"| S
    S1 -.->|"Reprise de la session A si admissible"| O1
    S2 -.->|"Reprise de la session B si admissible"| O2
    T1 -->|"approved corrélé : once pour A"| P1
    T2 -->|"approved corrélé : once pour B"| P2
    T1 -.->|"Demande de validation automatique"| A
    T2 -.->|"Demande de validation automatique"| A
    A -.->|"Décision structurée corrélée"| T
    X1 -->|"Ressources couvertes par A"| W
    X2 -->|"Ressources couvertes par B"| W
```

- **Un mandat = une opération** : un fichier ou une commande, avec
  corrélation de `requestId`, `approval_id`, `change_id`, `run_id`,
  `reservation_version`, de la session et du répertoire.
- Le broker transporte et persiste ; **Codex décide**. Le contrôleur transmet
  l'approbation à la permission native correspondante avec une réponse
  `once`, consommable une seule fois.
- Les événements SSE et les relances techniques ne donnent aucune
  autorisation. Une décision absente ne vaut jamais approbation.
- Le gate terminal contrôle la clôture du job ; il reste distinct des
  décisions unitaires et ne remplace pas une permission OpenCode.
- Le mode manuel, utilisé par défaut, attend une décision HTTP explicite de
  l'orchestrateur sur `POST /decision/<requestId>`. Le mode automatique
  sollicite une session Codex de validation via Codex App Server.
- Le broker notifie le contrôleur sur `POST /validation/request` et récupère
  la décision sur `GET /decision/<requestId>`. La readiness est publiée
  séparément ; `READY` ne vaut jamais approbation.
- Avant de travailler, chaque RUN réserve atomiquement son change, son
  intention et son manifeste, après examen des dépendances. Les périmètres
  peuvent se recouvrir ; les accès temporaires coordonnent lectures compatibles
  et écritures exclusives. Codex examine aussi les dépendances sémantiques.
- Le contrôleur vérifie la couverture de chaque mandat et sa génération
  avant de transmettre `once` à la permission native de la bonne session.
  Les décisions, gates, reprises et checkpoints restent propres au RUN.
- La publication protège les ressources utiles et leurs révisions ; les pairs
  indépendants poursuivent. La quiescence commune concerne les opérations
  globales explicitement autorisées. Une libération exige ses preuves.
- Ajouter un RUN ne purge ni ne reconnecte le broker. Les opérations
  globales de cycle de vie exigent une réconciliation coordonnée.

Les cylindres représentent les états persistants des composants, sans
imposer un fichier ou un emplacement partagé. Les flèches en pointillés
identifient les voies SSE, les reprises techniques et le chemin de décision
du mode automatique. La publication désigne l'intégration dans la référence
commune du projet ; elle n'autorise pas un commit ou un déploiement.

## 5. Composants

### 5.1 Broker MCP

Le broker constitue le cœur de CAB. Il gère les validations, la corrélation, la persistance, le journal, les expirations, la reprise, la readiness, le diagnostic et les remédiations techniques contrôlées.

### 5.2 Contrôleur Codex

Le contrôleur reçoit les demandes du broker, sollicite Codex dans un contexte de validation dédié et rend les décisions disponibles au broker. Il ne remplace pas le broker et ne modifie pas le projet suivi.

Après une décision explicite `approved`, il transmet uniquement cette décision
à l’unique permission native OpenCode corrélée, puis la considère consommée.
Il ne peut jamais transformer un objectif de job ou une liste de fichiers et de
commandes en approbation générale.

### 5.3 Supervision

CAB observe OpenCode par une voie SSE directe indépendante du cycle MCP. Cette voie sert à confirmer l'activité réelle et à réconcilier l'état après reconnexion ou divergence.

### 5.3.1 Moniteur web indépendant

CAB Monitor 1.10.7 fournit une vue locale des briques, des RUN et des changes,
sans appel LLM. Son processus indépendant reste accessible pendant une panne
du contrôleur ou du superviseur. Il agrège des observations filtrées, avec
fraîcheur explicite, puis actualise les navigateurs par SSE. Le port par
défaut est 8790, configurable, avec écoute loopback uniquement.

L'avancement X/Y correspond aux tâches cochées dans le change OpenSpec. La
phase observée, le jalon prouvé et le gate du RUN restent distincts de ce
compteur. La page expose aussi la limite effective de commande du contrôleur.
`GET /api/identity` expose uniquement version et workspace pour le bootstrap
CAB ; `GET /api/snapshot` reste la vue multi-RUN du tableau de bord. Le
bootstrap n’en lit pas le contenu. Le moniteur ne décide, ne relance et ne
modifie aucun RUN.
Depuis 1.7.1, il propose des commandes explicites de cycle de vie des briques,
protégées par leur propriété et la quiescence CAB, ainsi qu'un rangement privé
des lignes. Les archives et suppressions du moniteur ne touchent pas les
sources du projet observé. ARCHIVES conserve les RUN et changes rangés ;
désarchiver un RUN rétablit uniquement son affichage. La carte Web possède
son propre redémarrage, indépendant des RUN et des autres services.
/CAB start et toute entrée ou reprise de session de codage pilotée autorisée
préparent ou vérifient son service systemd indépendant dès la résolution du
workspace, avant PLLM et les prévols, même avec services CAB réutilisés.
Aucune activation au login n’est effectuée. Une instance active conforme est
réutilisée sans redémarrage. /CAB stop et la réinitialisation CAB le préservent pour afficher
les composants indisponibles. Son état de démarrage est signalé séparément
et sa vérification compare version et workspace réels.


ETAT présente la situation opérationnelle observée et ÉTAPE le cycle du
change, par exemple WAITING et Implémentation 6/11. La phase technique reste
consultable dans le détail. Les onze étapes ont des positions stables et
acceptent les retours, notamment de Revue vers Implémentation, avec historique
persistant. Les versions affichées proviennent des composants observés.

Le menu STATS présente les agrégats statistiques JSON filtrés du contrôleur,
avec sélection courante, dernière livraison, 24 h, 7 jours, 30 jours et filtre
RUN. Les sources natives et importées restent séparées ; couverture, fraîcheur
et compteurs cumulatifs sont explicites. La maintenance statistique permet
une purge manuelle des historiques antérieurs à 1/3/7/30/365 jours, après
prévisualisation puis confirmation. Elle préserve les contextes actifs ou
référencés, les états opérationnels et les preuves métier. Cette exception
de maintenance ne permet aucune décision, permission ou modification de RUN.

À l’étape Nettoyage, CAB vérifie la restitution des ressources avant
Publication. CAB vérifie les preuves et fournit l’inventaire Git du projet.
Le codeur demande la validation du développeur pour les fichiers étrangers
qu’il propose de supprimer.

### 5.4 Plugin Codex

Le plugin `cab-approval-bridge` regroupe les skills `approval-bridge` et `coding-session-statistics`, les scripts du contrôleur et de supervision ainsi que les métadonnées nécessaires à son intégration Codex. Le plugin autonome `cabu` fournit l’entrée skill pour l’update CAB. La marketplace versionnée à la racine du dépôt dans `.agents/plugins/marketplace.json` distribue les deux plugins depuis `plugins/`.

L'orchestrateur prépare la collecte dès le début de chaque change. Après
chaque archivage OpenSpec autorisé et réussi, il fait produire et vérifier
`STATISTIQUES.md` dans le dossier d'archive avant la clôture normale. Un lot
exige un rapport par archive. Les mesures absentes restent `N/A` motivées ;
une publication échouée laisse le cycle incomplet, sans réarchivage.

### 5.5 Commande `/CAB`

La commande unique de pilotage est `/CAB`, définie dans
`.codex/commands/CAB.md`. `/CABU` sans argument équivaut exactement à
`/CAB update` et charge le fichier frère canonique de même version. `/cab`
n’est pas pris en charge ; aucun fichier `cab.md` n’est distribué.


`/CAB` est une commande destinée à l'agent Codex et versionnée avec CAB dans
`.codex/commands/CAB.md`. Elle orchestre l'exploitation du dispositif de
communication entre le broker MCP et l'agent Codex ; elle ne rend aucune
décision d'approbation.

Le skill du plugin `cabu` et la commande `/CABU` sont deux entrées vers la
même procédure canonique `/CAB update` ; aucune ne duplique sa logique.

- `/CAB status` : affiche en lecture seule un tableau synthétique par RUN et
  change, avec réalisé, en cours, restant, activité ou attente explicite d’un
  pair ; les preuves actuelles sont recoupées sans modifier le projet suivi ;
- `/CAB start` : purge l'ancien état technique après contrôle d'inactivité,
  vérifie le MCP actif, initialise la supervision et crée une nouvelle session
  maîtresse ; la reprise ordinaire conserve son état et sa session, sauf
  remplacement vérifié par `/job/recover`. Un prévol divergent conserve sa
  candidate et le runtime selon la section 7 ;
- `/CAB test` : vérifie le chemin complet de validation dans cette session ;
- `/CAB run` : maintient le job piloté et ses mandats unitaires dans cette
  même session, sauf récupération explicite contrôlée conservant le RUN ;
- `/CAB update` (`/CABU` sans argument) : préparation à chaud, comparaison des
  artefacts et bascule des seules briques nécessaires ; continuité certifiée
  lorsqu’elle est disponible, repli protégé sinon, sans activation au login.
- `/CAB stop` : arrête uniquement les ressources CAB qu'elle a créées, sans
  arrêter OpenCode ni le broker MCP géré par OpenCode.

## 6. Readiness

CAB expose quatre états synthétiques :

- `READY` : fonctionnement nominal ;
- `DEGRADED` : fonctionnement dégradé mais potentiellement récupérable ;
- `BLOCKED` : progression impossible sans résolution du blocage ;
- `HUMAN_REQUIRED` : intervention humaine explicite nécessaire.

## 7. Résilience

CAB est conçu pour supporter les redémarrages, arrêts non propres, validations en attente, notifications interrompues, indisponibilités temporaires du contrôleur, pertes de SSE et tentatives de remédiation interrompues.

La récupération ne doit jamais inventer une décision métier. L'orchestrateur
peut demander au contrôleur un remplacement explicite de session dans le même
job après gel, réconciliation technique et prévol natif prouvé. Le périmètre,
les critères et le dernier jalon sont conservés ; les anciennes autorisations
exécutables sont invalidées. Le superviseur ne crée pas la nouvelle session.
Après un prévol de récupération divergent ou incomplet refusé sans effet,
l'orchestrateur conserve sa candidate, le job et le runtime sans renouvellement
ni purge. Il réconcilie les demandes, permissions et preuves avant retry
explicite dans /job/recover, avec requête et approbation neuves. Le contrôleur
conserve le gel jusqu'au prévol exact et complete prouvé ; les preuves
historiques restent intactes et aucun travail validé n'est rejoué. Un délai
MCP seul conserve le polling de la même approbation. Effet inconnu ou preuve
manquante suspend la reprise ; OpenCode reste ouvert.

Les mandats lecture seule désactivent les outils natifs et d'écriture via
l'API de messagerie, plutôt que de dépendre du seul texte du mandat.

Depuis CAB 1.0.2, retry accepte aussi le REJECTED obtenu par poll_approval ou
get_approval après timeout de request_validation, pour la même approbation,
avec décision locale rejected non consommée et identités/opération exactes.
Un timeout seul ou PENDING seul reste insuffisant ; chaque demande enregistrée
doit avoir un refus terminal. Un arrêt ciblé explicitement demandé par le
développeur reste distinct de retry : gate BLOQUÉ et réconciliation avant
désarmement et libération, sans purge ni interruption des autres RUN.

## 8. Remédiation

CAB distingue observation, diagnostic, remédiation contrôlée et intervention manuelle.

Les actions automatiques sont désactivées par défaut et doivent être explicitement autorisées. Une remédiation automatique ne peut concerner qu'un état technique déterministe et sans ambiguïté métier.

## 9. Sécurité

CAB applique le moindre privilège, des interfaces locales, l'absence de MCP réseau, des décisions explicites et corrélées, l'absence de secrets dans les journaux, le refus des incohérences ambiguës et la séparation entre supervision, décision et projet piloté.

Pour sa base PostgreSQL, CAB utilise l’identifiant unique `cab_app` pour
l’application, les migrations, les sauvegardes et la réplication locale Electric.
Le compte possède les objets de la base CAB. Le proxy CAB contrôle les
projections accessibles aux clients Web.

## 10. Indépendance et distribution

CAB est versionné et distribué indépendamment des projets qu'il pilote.

Il a vocation à être distribué sous forme de dépôt Git source, plugin Codex, skill Codex embarquée et commande `/CAB`. Un paquet système ou une image de déploiement pourront être ajoutés lorsqu'ils auront été spécifiés.

## 11. Spécifications OpenSpec

OpenSpec est la source de vérité normative des capacités CAB. La décomposition de référence est la suivante :

- `approval-workflow` : demandes, corrélation et décisions explicites ;
- `approval-persistence` : magasin durable, journal intègre et reprise ;
- `controller-transport` : contrôleur Codex local et contrat HTTP ;
- `supervision-remediation` : readiness, SSE et remédiations contrôlées ;
- `persistent-job-supervision` : contrat durable, gate terminal et reprise
  corrélée de la session ;
- `codex-integration-distribution` : plugin Codex, commande d'orchestration
  `/CAB` et distribution.
- `archive-session-statistics` : collecte auditable et rapport obligatoire
  après chaque archivage OpenSpec réussi.
- `concurrent-run-coordination` : réservations, accès et exceptions communes ;
- `native-session-statistics` : agrégats filtrés et attribution ;
- `local-web-monitor` : supervision web indépendante ;
- `monitor-management` : commandes des briques et catalogue privé ;
- `web-statistics-retention` : consultation et purge confirmée des historiques ;
- `active-component-update` : transactions de mise à jour et maintenance.

Les spécifications détaillent les comportements attendus ; ce document conserve le cadrage architectural général.

## 12. Évolutivité

CAB peut évoluer vers de nouveaux diagnostics, remédiations contrôlées, mécanismes de supervision, modes de packaging ou intégrations compatibles, tout en conservant la neutralité du broker et la corrélation explicite des décisions.

## 13. Hors périmètre

CAB n'a pas vocation à remplacer OpenCode ou Codex, fournir un système d'authentification, exposer un MCP public, modifier automatiquement le code d'un projet, approuver implicitement une action ou stocker des secrets applicatifs.

## 14. Chaîne de développement

Outils :

* OpenSpec : spécifications ;
* OpenCode : agent de codage ;
* Codex    : orchestrateur ;
* Git local et distant : versionnement ;
* VS Code / Geany : développement ;

Architecture :

```text
                    Développeur
                        │
            interaction / validation
                        │
             ┌──────────┴──────────┐
             ▼                     ▼
         OpenCode               Codex
      Agent de codage        Orchestrateur
             ▲                     │
             └──── Bridge MCP ─────┘
                                   │
                                   ▼
                                  GPT
                     Analyse / Revue / Validation
```

OpenCode fournit les travaux des sessions pilotées ; Codex les contrôle et
les valide explicitement. Une demande SCM explicite place son destinataire
dans le rôle de codeur direct, sans initialiser un pilotage OpenCode.

Codex intervient en analyse, en revue de code, et en validateur.

## 15. Documents complémentaires

- `AGENTS.md` : règles applicables aux agents ;
- `TECHNICAL.md` : fonctionnement technique et configuration ;
- `BUILD.md` : construction, installation, packaging et distribution ;
- `README.md` : présentation publique synthétique ;
- `CHANGELOG.md` : historique des évolutions ;
- `openspec/specs/` : contrats fonctionnels et techniques normatifs.

## 16. Documentation officiel

## Pilotage concurrent 1.10.7

Le profil concurrent partage un OpenCode, un broker MCP stdio et un contexte
absolu de projet. Plusieurs RUN possèdent chacun leur session, contrat,
permissions et preuves. Un registre technique réserve atomiquement changes et
intentions, puis attribue les accès temporaires aux ressources ; Codex examine les dépendances et conserve l'autorité
de décision. Une réservation ne vaut jamais approbation.

Le même RUN peut enchaîner des changes après libération prouvée, avec une
nouvelle session et une génération fraîche. La publication protège ses ressources et leurs révisions sans suspendre les pairs indépendants.
Le cycle parent reste en attente si le travail restant dépend d'un autre RUN.
Le démarrage d'un RUN rejoint l'infrastructure sans purge. Les procédures de
purge et d'arrêt communes décrites ailleurs s'appliquent seulement à une
réinitialisation globale exclusive, après quiescence et réconciliation.

La capacité OpenSpec concurrent-run-coordination définit ces garanties.
Le protocole détaillé est dans `plugins/cab-approval-bridge/skills/approval-bridge/SKILL.md` et son index `references/protocol-index.md`. Les worktrees ne font
pas partie du profil concurrent initial. Les prompts directs ne sont pas
exécutés en concurrence avec ces RUN et ne sont pas modifiés par cette évolution.

## Réutilisation du broker externe — 1.10.7

La maintenance ordinaire peut réutiliser un jeu broker déjà cible sous un
autre compte, avec preuve explicite et sans écrire ses artefacts. Les versions
sur disque et chargées restent distinctes. Après intention de déconnexion,
une panne conserve le gel pour récupération vers le jeu autorisé ; elle ne
prétend pas restaurer le processus disparu. OpenCode, sa configuration et les
PAUSE restent conservés. La préparation SCM et ses essais ne déploient rien.

## Environnements de test — 1.10.7

Un change réserve durablement ses environnements Docker/LXC avant préparation et les conserve entre ses commandes. La fin des tests, le nettoyage et la vérification de restitution sont distincts et corrélés. Les pairs attendent seulement les environnements incompatibles ; interruption et délai ne libèrent rien. Ces réservations concernent les RUN du même registre CAB, sans changer les permissions unitaires.

La vue Web possède une cadence réglable depuis sa page et un mode Manuel. Les états, compteurs et détails restent ceux du snapshot daté jusqu'à la prochaine vue appliquée ; les commandes de gestion contrôlent séparément la fraîcheur courante. La carte Web indique Disponible pendant les trente minutes suivant un rafraîchissement réussi de cette vue, puis Non observé. La collecte des autres briques conserve ses règles de fraîcheur.

Les navigateurs externes de test déclarés dans DEVOPS.md, actuellement Chromium et Firefox, suivent aussi ce cycle avec les clés `browser:<hôte>/<navigateur>`. La réservation reste détenue jusqu'à fermeture des sessions WebDriver/BiDi et processus, libération des ports et profils temporaires du change, nettoyage puis vérification distincts. Les sessions utilisateur préexistantes sont préservées. Les ensembles navigateur/conteneur sont acquis atomiquement ; des mécanismes indépendants peuvent avancer.

## Sélection du modèle de codage — 1.10.7

Appliquer [la politique de modèle](plugins/cab-approval-bridge/skills/approval-bridge/references/model-policy.md) : un modèle explicite du prompt garde sa priorité ; sinon PLLM en mode automatique. Sans raisonnement explicite, demander medium ; si cette variante est indisponible, demander high sur le même modèle avant la politique PLLM suivante. Un modèle imposé incompatible bloque. Le catalogue public et les variantes réelles ne remplacent pas le prévol exact. Le choix validé est persisté et transmis explicitement lors des reprises ; broker et moniteur restent sans sélection LLM, et le validateur Codex conserve son rôle distinct.

La preuve du broker reste liée au processus OpenCode, y compris lorsqu'un de ses threads secondaires l'a créé. Cette reconnaissance conserve les contrôles d'identité et d'unicité sans modifier les permissions ni fermer OpenCode.

La session de pilotage choisit le budget de lecture du catalogue natif /provider via providerMaxBytes ; CAB applique la valeur de cet appel sans plafond fixe ajouté, sans modifier les modèles existants.

Le raccord du modèle prépare et transmet explicitement le catalogue public du skill actif. Il conserve les identités logiques/native et les variantes corrélées, sans choisir un autre modèle ni changer les priorités PLLM. La publication par le développeur et l'activation coordonnée restent distinctes de la livraison source.

CABU 2.1.6 conserve les RUN sans notification pendant sa coupure technique.
La reprise restaure les états persistants et interdit tout rejeu implicite
des permissions consommées. Les mesures et limites de durée figurent dans
TECHNICAL.md, section « CABU 2.1.6 : coupure courte et reprise ».

La distribution 2.1.6 expose les plugins et skills CAB/CABU en majuscules.
Les identifiants publics de référence sont recensés dans README.md ; la
migration et les chemins conservés sont précisés dans BUILD.md.

### Prérequis de mise à jour 2.1.6

Le credential systemd est vérifié avant coupure ; sa source project.env n’est utilisée que sur option explicite et n’est pas obligatoire pour les projets sans OpenCode. Le mode mixte protège les releases des services et garde le broker source ordinaire. Les causes de démarrage restent disponibles après repli. Voir BUILD.md pour le raccord privé ; aucune activation n’est déduite de la préparation source.

### Compatibilité des catalogues PLLM — 2.1.6

CAB accepte strictement le schéma 2 à six politiques et le schéma 3 à sept politiques, sans réécrire le catalogue. Les priorités, dates, sélection courante, medium et prévol natif restent contrôlés ; mode7 peut être sélectionné puis conservé dans le job. Les jobs existants conservent leur choix hors transition explicite qualifiée à chaud. Le raccord utilise le catalogue public du skill actif, vérifié par /model-policy/resolve avant nouveau job. Aucune activation ou réussite de CAB test n’est déduite de la qualification source.

### Pagination et prévol natif V2 — 2.1.6

Le client n’envoie order que sur la première page et conserve les curseurs opaques. Le prévol peut corréler un échange natif unique complet lorsque l’utilisateur omet le modèle : la réponse assistant fournit alors le modèle/variante réellement utilisés, avec les dates et gardes habituelles. Aucun champ utilisateur n’est inventé. Les échanges ambigus ou contradictoires restent refusés. La preuve héritée et le choix des jobs existants sont conservés.

### Continuité lors d'un redémarrage OpenCode

À la disparition de l'instance OpenCode, les services CAB restent actifs et protègent les effets pendant qu'ils vérifient la nouvelle instance, son propriétaire, la location MCP et les sessions conservées. Les RUN vérifiés peuvent poursuivre indépendamment ; une session non vérifiée reste protégée. Aucun RUN, job, gel ou réservation n'est purgé, et aucun effet n'est rejoué. Un arrêt explicite conserve sa procédure de fermeture. La préparation source ne constitue aucune activation.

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

## Découverte non autorisante — complément 2.1.10

Le diagnostic Code Mode admet aussi un unique search à données littérales
suivi du retour d'une chaîne littérale fixe. La liste toolCalls doit être
exacte, terminée, concordante et non tronquée. La projection reste
cab_codemode_discovery ; le texte, même APPROVED, n'a aucune autorité.
Une variable, un appel ajouté ou une expression inconnue conserve le refus.
Ce complément ne change ni admission MCP, ni permissions, ni once, ni fin.
La distribution commune est 2.1.10 ; les preuves 2.1.8 restent historiques.

### Édition native et attente de mandat — 2.1.10

L’édition partielle native `edit` d’OpenCode 2.2 est qualifiée sur banc privé
avec décision CAB, accès, ask/once et contrôle du contenu. Le catalogue natif
reste distinct de search MCP. Entre deux mandats d’un RUN piloté, le
superviseur publie son attente à l’orchestrateur sans relancer le codeur.
Le skill CAB, la commande CAB et TECHNICAL.md portent les détails applicables.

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


## Diagnostics des décisions — source2.1.32

Les refus de décision auparavant400 vides rendent un JSON filtré avec code,
message français fixe et decision_recorded. Révision périmée, contexte,
doublon et validation inconnue sont distingués sans exposer les données du
mandat. Les gardes et succès existants restent inchangés. Le champ indique
la présence locale d’une décision, pas son application native. Procédure :
[diagnostics distribués](plugins/cab-approval-bridge/skills/approval-bridge/references/decision-http-diagnostics.md).


## Coordination des incidents CAB

Chaque correctif CCAB est qualifié selon cinq exigences communes :
caractère agnostique, résilience, idempotence, autonomie de CAB et du LLM
et admission des variantes conformes. La spécification
`corrective-incident-queue` définit les critères et les scénarios.

Le plugin, le skill et la commande CCAB distribués depuis integrations/codex/ccab et integrations/commands portent le mandat des correctifs CAB nécessaires sous SCM avec CICD, y compris les écritures OpenSpec et l’activation requise. Le correcteur coordonne les déclarants sans imposer de nouveau chat ni redemander le mandat pour chaque correctif ou fichier. Les propriétaires des projets déclarants conservent leurs mandats et permissions ; leurs fichiers préexistants ne sont pas attribués implicitement. Livraison, activation et retour vérifié restent des preuves distinctes ; une purge globale exige sa demande explicite.


## Entrées modèle du client V2

CAB2.1.32 refuse le champ natif model.variant dans les écritures du client avant HTTP et indique model.reasoning. Les lectures natives conservent variant ; la conversion est explicite. Contrat, exemples et compatibilité : [model-policy.md](plugins/cab-approval-bridge/skills/approval-bridge/references/model-policy.md). Cette livraison source ne prouve aucune activation.


## Changement à chaud du fournisseur et du modèle

CAB2.1.32 accepte un nouveau choix explicite indépendant de l’ancienne politique ; en son absence, la session suit la PLLM. La transition conserve RUN/job/session et historique, sans réarmement. Le raccord natif des clés et la nouvelle politique restent explicitement coordonnés, sans fermeture d’OpenCode ni copie de secret dans CAB. Procédure, limites et reprise : [hot-model-switch.md](plugins/cab-approval-bridge/skills/approval-bridge/references/hot-model-switch.md). Après SCM réussi, CABU puis information des sessions sur activation vérifiée sont obligatoires ; aucune application implicite aux jobs réels.


## Continuité historique après raccord

CAB2.1.32 corrige l’entrée CLI par lien et distingue adoption du modèle et continuité historique. Une preuve native texte seul sous deny dans la session existante est requise avant reprise ; la sonde fraîche ne suffit pas. La limite Responses inter-comptes2.2.0 est explicitée sans réparation fictive, purge ou mise à niveau implicite. Voir [account-bound-history.md](plugins/cab-approval-bridge/skills/approval-bridge/references/account-bound-history.md).


### Projection portable du contexte — CAB2.1.32

Le module context-portability distribué prépare un hook natif ciblé sur session, modèle, connexion opaque et anciens messages. Après transition PLLM/compte, les anciens raisonnements et métadonnées fournisseur ne sont plus renvoyés ; historique enregistré, textes et contrats d’outils restent préservés. Le banc exact2.2.0 qualifie chargement à chaud, même modèle/SID/PID et isolation du pair. L’application réelle exige la frontière du propriétaire et un échange historique sans outil avant prévol CAB et reprise ; voir portable-context.md du skill. Aucune clé, nouvelle session ou bascule de politique n’est déduite de CABU.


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

## Priorité d’efficacité et d’autonomie

Les évolutions CAB optimisent le temps, les tokens d’entrée/sortie et surtout
le cache de prompts côté fournisseur LLM, avec autonomie maximale de
l’orchestrateur dans le change. Stabiliser les instructions communes, placer
les données variables après le préfixe réutilisable et transmettre des preuves
compactes. Les observations de sécurité restent fraîches ; un cache local de
fichiers ne prouve pas une lecture en cache LLM. Exploiter tokens.cache.read/write,
latence et coût lorsqu’ils sont exposés ; indiquer N/A sinon. Aucun hit ou gain
n’est déduit de la seule stabilité du prompt. Cette livraison réutilise des
preuves et fixe cette priorité, sans modifier une politique de cache fournisseur
ni revendiquer un benchmark LLM facturé.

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

## Documentation de présentation

Le README décrit le projet et son utilisation courante, sans journal de versions ni accumulation de correctifs. L’historique des versions relève exclusivement du CHANGELOG ; les procédures détaillées sont distribuées dans les références du protocole.

Chaque change qui modifie les sources d’un projet CAB inscrit son entrée
horodatée dans le Changelog du projet. Le codeur la rédige pendant l’Action
de l’étape 11. Le report de ce journal dispose de sa propre preuve, à
côté de la publication et du report général de l’arborescence.

## Réconciliation après archivage
Le propriétaire d’un RUN direct WORKING utilise la commande publique
`run.reconcile_archive` pour substituer le chemin actif disparu par son archive
datée. Digest optimiste, frontière sans effet protégé et audit sont obligatoires.
SID, RUN, génération, gel natif et reçus restent conservés ; aucun test n’est rejoué.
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


L’accueil `/projects/<ID>` est la destination de la sélection d’un projet et
de sa maison ; les sessions sont accessibles à `/projects/<ID>/sessions`.
Les valeurs publiques de `project.env` sont mémorisées dans `projects` pour
un premier affichage immédiat. La relecture à la sélection et la surveillance
externe actualisent ensuite l’écran par Electric, sans bloquer l’affichage.
Le nom, la version et les types sont filtrés ; la projection publique
ne contient pas de secret. L’édition des identifiants est réservée à un
administrateur authentifié. La page Forges affiche toujours Git local, Forgejo,
GitHub et GitLab. Une forge sans cible de dépôt est indiquée « Non configurée »
et conserve son éditeur de configuration.

L’Overview d’édition permet à l’administrateur d’activer ou de désactiver
chaque forge distante. À 0, la carte grisée conserve son éditeur et CAB
omet cette forge des opérations distantes. Une configuration dont l’accès
ne peut être validé reste à 0.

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

## Surveillance Git récursive

La plateforme surveille les dossiers des projets enregistrés, y compris après déplacement, et regroupe en mémoire les changements avant la réconciliation de leur état Git. Les trois délais sont administrables en base ; une seule analyse est active pour l’ensemble des projets.

## Git des sessions et CI/CD

Pour les nouveaux RUN de change avec GIT ou CICD, CAB réserve un worktree
privé avant le codage. Chaque RUN vérifie l’identité native et la racine
de ses écritures. La publication compare la branche cible à la révision
qualifiée et conserve les reçus de reprise. Une reprise appuyée par les
preuves du RUN passe par les commandes CAB d’inspection, d’aperçu,
d’application et de suivi.

L’alignement manuel vise la restitution des worktrees secondaires devenus
inutiles. CAB protège les copies nécessaires aux changes ouverts et aux
sessions actives ou en pause. Le reçu présente les décisions dont dépend
le retrait des autres copies et permet la reprise après leur résolution.

CAB conserve l'instantané Git initial des nouveaux changes, les réservations
coopératives des fichiers et les index isolés des sessions. Les agents demandent
les opérations au service ; Git et la mise à jour PROJECT_VERSION appartiennent
à CAB. Le plugin CICD transmet la version et suit les reçus, y compris les
builds DIU sur le projet courant et les éventuelles releases différées.
Le global STATISTICS.md reste une production partagée de CAB, indexée après
chaque écriture avant libération de sa réservation.

La finalisation des sessions inclut un dernier commit des statistiques et des
blocages, envoyé et vérifié avant CLOSED ou BLOCKED. CAB y déplace le tag de
version sans préfixe v. Le service porte cette logique, ses réservations et ses
reçus ; les skills en décrivent l'usage sans exécuter Git à sa place.

## Catalogue Actions

Le plugin PROMPT et la commande source `/PROMPT` donnent accès au catalogue
CAB dans la conversation de travail. `$prompt LIST` consulte les métadonnées et
`$prompt RDB` lance le diagnostic direct depuis sa révision active. La sélection
retrouve le projet autorisé et le protocole CAB correspondant à la procédure.

NCP et NCPP évaluent la légitimité des chemins dans la racine du projet.
La suppression d’un chemin ou d’un lot demeure une décision explicite
du développeur. DOP et DOPP orientent vers ces prompts à partir d’indices.

Le catalogue réunit les prompts du référentiel et les mandats CAB. Un lancement
depuis le catalogue repose sur au moins un prompt et peut être complété par des
mandats autorisés. Tout nouveau RUN inclut le mandat CAB avec sa révision.
Le service utilise le cadrage enregistré à la reprise. Le catalogue indique
les parcours d’exécution des prompts distribués et les procédures continuent
à déterminer les autorisations applicables. SCM et SCMP exigent une demande
explicite pour un commit local et une autorisation explicite de publication
ou de livraison, donnée directement ou au moyen du mandat applicable.
Les nouveaux RUN locaux conservent leur version dès l’étape Versionning.
TED vérifie l’égalité de version du déploiement et des sources avant le report.
Pour un déploiement qui inclut une migration réversible, TED rattache le Web, le runtime et le schéma à la même recette sur le service actif.
Le changement de version relève du parcours de publication autorisé.

Les tableaux Mandats et Prompts reprennent les styles des onglets et liens RUN
des Sessions. Ils affichent les compteurs de mots et de tokens estimés. La
fiche donne accès au Markdown intégral et présente quatre niveaux de titres.
L’enregistrement vérifie la révision et la version.

Les tableaux Sessions affichent le nombre d’étapes terminées par RUN et la dernière étape jouée sur deux lignes. CAB actualise cette colonne via Electric.
Une dispense finale validée ou une dispense prévue par le profil du RUN compte dans le total. Le détail du RUN signale la décision, par exemple pour une publication non demandée. Une revalidation d’archive clôturée peut ainsi afficher 12/12 avec cinq étapes exécutées. Les archives dont le décompte est vérifiable et incomplet sont épinglées pour le propriétaire du RUN.

Les onglets Sessions des vues globale et par projet affichent le lot attesté du change. La colonne Horodatage sépare la date de l’heure et affiche l’archivage pour une archive, y compris dans les épingles.
