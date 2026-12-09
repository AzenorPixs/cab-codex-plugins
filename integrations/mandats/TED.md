# Travail En Direct

Version : 0.1.5

Pour intervenir sur l’ensemble des sources d’un projet, préparer le worktree
privé du RUN avec CAB. Au prévol TED, transmettre
`deployment={"profile":"project-worktree"}`. Ce profil utilise
l’arborescence du projet présent sur l’hôte, y compris les commandes, les
skills et les plugins. Il s’applique aux projets dont le RUN prépare un
worktree CAB. Le périmètre d’écriture reste celui du RUN.

Réserver les chemins à chaque passage, éditer dans le worktree et appeler
`session_git_finish_write` sur les chemins concernés. Réserver la clé
`reservation_key` retournée par TED pour les essais, la revue et les
contrôles d’archivage. Les essais lisent le worktree via
`CAB_TEST_DEPLOYMENT` en lecture seule et écrivent dans l’atelier.
Relire l’empreinte via `status`, puis appeler `review` avec cette empreinte.
Après acceptation, l’action `report` atteste les écritures vérifiées dans
le worktree qui sert déjà de source au RUN. Une revue refusée conserve la
copie isolée pour correction. L’installation d’un paquet reste une
opération de déploiement distincte.

Pour qualifier un déploiement existant, suivre le parcours ci-dessous.

Au prévol du RUN, fournir à `ted_host` le répertoire absolu du projet
déployé sur l’hôte, le chemin relatif du marqueur public de version et la
correspondance entre les fichiers source cadrés et leurs fichiers déployés.
CAB vérifie l’égalité de la version effective de l’hôte et des sources,
les droits du codeur et un point de restauration
avant de réserver le déploiement. Si le prévol refuse, annoncer le motif,
le repli vers l’atelier et le fait que le portail installé continue à servir
sa version active. Le reçu indique `test_target=workshop` et
`portal_updated=false`.

Pour un déploiement qualifié, utiliser `ted_host` pour appliquer les
modifications sur l’hôte et le contrôle de test du RUN pour les vérifier
depuis l’atelier du RUN sous /tmp. CAB expose la cible réelle du
déploiement en lecture seule via `CAB_TEST_DEPLOYMENT`. Les fichiers
générés sont nettoyés à l’étape Nettoyage. Fournir l’empreinte à la
revue TED. En cas d’échec, demander la restauration du déploiement sur le
même RUN. Une dérive suspend l’intervention concernée.
Après le prévol, les contrôles portent sur les empreintes des fichiers réservés.

Après acceptation de la revue, réserver les fichiers source à reporter et
demander le report. CAB copiera les contenus revus et contrôlera leur
empreinte dans la racine d’écriture du RUN, y compris le worktree privé
lorsqu’il existe. Terminer l’écriture source selon le protocole du RUN.
Après une mise à jour du moteur, requalifier le candidat de paquet déjà
admis avec son manifeste et ses empreintes de référence. Renouveler les
réservations et les preuves de test et de revue avant le report.
À la clôture, CAB applique et vérifie la même version sur l’hôte et dans les
sources. Un mandat NV effectif conserve la version initiale. Pour un déploiement
ordinaire, le marqueur numérique doit être modifiable si le RUN incrémente sa version.

Les actions TED sont `preflight`, `status`, `edit`, `review`, `restore`
et `report`. Le prévol attend `deployment.root`, `deployment.version_file`
et `deployment.files`, indexé par chemin source. L’édition attend `source`,
`expected_digest` et le nouveau `content`. La revue attend l’empreinte
`digest` du déploiement et la décision booléenne `accept`.

Pour les prompts actifs de CAB, utiliser le profil `cab-actions`. Avant le
prévol, une autorisation d’administration locale
`cab call ted.catalogue.authorize --admin` rattache les fichiers exacts au
projet, au RUN et au codeur. Elle attend `project_id`, `run_id`,
`request_id`, `authorization` et la correspondance `files`, par exemple
`{"integrations/prompts/SCM.md": "SCM.md"}`.

Transmettre ensuite `deployment.profile="cab-actions"` et la même
correspondance à `ted_host`. CAB qualifie la projection du catalogue actif.
Le manifeste officiel fournit sa version initiale si CAB ne connaît aucune
version effective pour ce déploiement. Le report et le versionnage du catalogue
préservent les fichiers du paquet.
Les modifications, le contrôle d’empreinte, la restauration et le report
suivent les reçus du même RUN.

Pour le runtime Python installé de CAB, transmettre la racine
`/usr/lib/cab`, le marqueur `runtime-manifest.json` et les correspondances
exactes `src/cab_platform/…` vers `python/cab_platform/…`. CAB qualifie
le payload et prépare la copie privée du RUN. Réserver la clé renvoyée
à l’entrée de chaque étape qui utilise le déploiement. Les essais lisent
la copie, le report suit la revue et le nettoyage libère l’atelier.
L’installation du paquet relève de CABU.

Pour le frontend du même paquet, ajouter les chemins cadrés `frontend/…`
avec la même valeur comme destination. Le prévol vérifie également le
payload Web installé et reconstruit sa référence depuis les sources.
Les modifications frontend et Python utilisent la même copie privée.

Après la dernière édition, appeler l’action `build`. L’essai navigateur lit
`CAB_TEST_DEPLOYMENT/web` et, pour l’API modifiée, le runtime de
`CAB_TEST_DEPLOYMENT/python` dans le même candidat. La recette peut déposer
une capture `ted-preview-<request_id>.png` directement dans l’atelier pendant
cet essai. Après la réussite, appeler l’action `preview` avec ce
`request_id`. L’adresse `preview_url` du prévol présente le rendu de
qualification sur l’hôte et distingue le candidat du portail installé.
Elle cesse de présenter le rendu après une nouvelle édition ou le nettoyage.
