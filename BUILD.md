Version : 4.32.0

La migration `0039_ccab_incident_table` renomme la table des incidents en `ccab`. Elle conserve les identifiants, relations, preuves, claims et résolutions. Sauvegarder avant migration et vérifier l’empreinte canonique complète du registre avant/après à une frontière coordonnée.

Un reçu PARTIAL dont le commit est FAILED avant références peut être inspecté
puis repris par l’administrateur local avec un CAS exact, sans nouveau start ni
nouvelle version. La reprise ne rejoue pas la mutation de version/projection.
Les résolutions de code nécessitent les deltas et blobs exactement approuvés ;
les effets UNKNOWN restent protégés. Voir docs/platform-operations.md.

# BUILD.md — Codex Approval Bridge (CAB)

La migration additive `0078_project_state` ajoute la colonne nullable
`projects.project_state`. La synchronisation normale lit la déclaration
publique de `project.env`. La migration inverse retire la colonne dérivée
et conserve la déclaration locale.

La migration additive `0079_project_progression` ajoute quatre compteurs
nullables et les preuves de progression dérivées dans `projects`. La
convergence CAB les renseigne à partir des sources observables.

La migration additive `0052_run_cycle_summary` ajoute une synthèse dérivée JSON
sur les RUN. Sauvegarder avant migration ; le retour retire uniquement ce champ
et ne supprime aucune itération ni preuve temporelle. Le producteur temporel
existant remplit progressivement les RUN actifs et historiques après activation.

Les RUN de livraison cadrés sur une spécification canonique peuvent publier
leur rapport réel sous statistics/runs/<identité>/STATISTICS.md, sans migration
ni faux change. L’activation du paquet précède la reprise automatique de ces
clôtures ; une livraison déjà confirmée ne doit pas être rejouée. Le reçu
terminal conserve les documents, empreintes et destinations vérifiés.

La demande CABU porte une autorité de reprise nécessaire liée à son pair Unix
réel, son compte et sa version. Le reçu conserve ce périmètre ; le contrôle natif
le revérifie avant dispatch. Une révocation ne change pas la configuration du
fournisseur. Aucune confirmation répétitive ne remplace les gardes techniques.

Le build DIU lancé par CAB reçoit une umask022 limitée à ce subprocess ; l'umask
du service reste inchangée. La préparation fixe les modes des seuls payloads
publics générés (Python et Web) à0755 pour les répertoires et0644 pour les fichiers.
CABU contrôle les chemins publics du.deb, leur propriétaire et les versions
Python/manifeste avant toute invocation APT. Un payload privatisé ou périmé est
refusé avant installation. Ces contrôles ne modifient ni secrets, ni configuration
locale, ni profils utilisateurs et n'imposent aucune normalisation des projets.

La migration additive 0038 crée `cab_notifications` et
`cab_notification_receipts`. Sauvegarder avant migration. L'installation et la
mise à niveau publient uniquement la table des notifications dans Electric ;
les reçus de décision restent hors de son flux. La migration inverse supprime
les notifications et reçus : elle nécessite un choix explicite de restauration.

L’étape 10 Nettoyage traite les résidus de tous les tests du RUN dans
l’atelier identifié et attend les preuves de restitution des bancs.
Les RUN RCAM et RCAMP utilisent cette étape après leur revue d’audit.
Les répertoires temporaires de construction des artefacts de livraison sont
gérés par les constructeurs pendant la Publication.

La validation de l’Action Changelog porte sur le fichier racine réservé
à l’étape 11. Le reçu de livraison distingue l’état du journal local du
report général du worktree. L’historique publié et une préimage locale
attestée permettent de reporter le journal sans écraser un conflit réel.

## Livraison CAB — Debian et clients légers

Pour TED, le build et les fichiers temporaires peuvent utiliser l’atelier
du RUN. La recette fonctionnelle appelle le service actif de l’hôte. CAB
vérifie l’état chargé, le résultat de la recette et l’empreinte au moment
du report. Un build Web généré ou une migration exige un adaptateur qui
décrit sa mise en service et sa restauration au prévol.

Un déploiement Web à répertoire statique utilise le profil TED `active-web`.
Le répertoire servi et ses parents appartiennent à l’administrateur de
l’hôte. La bascule échange deux répertoires sur le même système de fichiers
et conserve le répertoire précédent jusqu’au report ou à la restauration
vérifiée. CAB lit les entrées publiques déclarées avec les droits du
propriétaire non privilégié du projet. Les octets rejoignent l’atelier
du RUN par un transfert borné qui écarte les liens et les fichiers privés.
Le build s’exécute sous le compte du RUN dans l’atelier.

CAB reconnaît son portail à partir du reçu de la livraison dont CABU a
vérifié l’installation. Pour un autre service, l’administrateur installe
une définition JSON dans `/etc/cab/ted-web.d/<identifiant-projet>.json`.
Elle déclare `root` (répertoire servi), `version_file` (marqueur de version
de l’hôte), `source_dir` et `inputs` (entrées à prendre en copie dans le
projet), `dependencies` (nom local et chemin relatif du projet déjà
installé), `argv` (commande de construction et arguments), `consumer`
(nom, origine HTTP de boucle locale et chemin du témoin) et `routes`
(chemins HTTP de recette et fichiers correspondants dans la génération).
Les paramètres réservés `{source}`, `{output}` et `{project}` désignent la
copie source, le répertoire de sortie et le projet monté en lecture seule.
Le témoin renvoie `consumer`, `incarnation`, `deployment_root` et `digest`.
L’empreinte est le SHA-256 de la table JSON triée des fichiers publics et de
leurs SHA-256. CAB la recoupe avec les réponses observées pour `routes`.

### Reprise d’une racine d’atelier

Le RUN déclare les chemins canoniques de `runtime_roots`. Si un RUN
déjà admis conserve un alias et que l’atelier s’est arrêté avant le
dispatch, sa connexion native peut appeler `run.runtime_roots.repair`
avec `request_id`, `expected_framing_digest` et la liste canonique
correspondante. CAB vérifie la demande et conserve le même RUN, la même
génération, les écritures et les reçus. La vérification reprend dans une
nouvelle tentative du passage concerné.

Quand le dossier d’un RUN bloqué contient déjà les écritures de son
index PENDING, la préparation du RUN de reprise vérifie le reçu de
clôture et les empreintes, puis rattache le worktree et l’index ensemble.
La base et les effets préexistants restent protégés.

### Réutiliser une installation et conserver un worktree archivé

Une reprise après livraison vérifie d'abord le reçu CABU déjà lié. Une
installation manuelle peut servir de preuve lorsque le propriétaire, la
version, l'empreinte du paquet vérifié et la chronologie concordent.
Les reçus et les constats de refus restent consultables dans leur RUN.

Une session clôturée peut être archivée avec l'action « Archiver et
conserver le worktree » lorsque le dossier de publication atteste sa
conservation et que l'index est retiré. L'aperçu établit la copie et le
reçu d'installation retenus. Lorsque CABU a déjà été vérifié, l'association
du reçu et l'archive sont enregistrées ensemble.

Le coût du passage Publication porte sur les contrôles exécutés dans le
RUN qui réutilise la livraison. Pour une ancienne fenêtre de durée nulle,
la projection peut être recalculée par « Réactualiser la session » si les
événements d'ouverture et de validation concordent. Les reçus et dates
scellées restent inchangés.

### Recette TED Web partagée

Pour préparer une recette commune sur CAB, les RUNs concernés demandent
`active-web` avec `concurrent=true` et `shared=true`. Chaque RUN édite les
fichiers Web cadrés sous `frontend/src/`, vérifie son candidat privé, puis
appelle `queue_candidate`. Le premier RUN prêt appelle `prepare_shared`
avec `runs`, la liste des RUNs consentants du même projet qui commence
par lui-même. CAB construit la génération composée avant la réservation
du portail. Un conflit de chemins, une base divergente ou un échec du
build laisse les candidats en attente.

Le premier RUN réserve le déploiement et appelle `activate_shared`
avec `batch`, l’identifiant restitué dans `shared_build.id`. Les autres
RUNs utilisent leurs passages habituels de vérification et de revue,
sans réserver chacun le déploiement. Chaque RUN vérifie la même génération
servie via `live_check`, exécute ses tests et décide de sa contribution.
Après les revues, chaque report prend ses propres réservations source.
CAB conserve le point de restauration jusqu’au dernier report.

Si un contrôle actif échoue ou qu’une revue rejette sa contribution,
le premier RUN appelle `restore_shared` avec le même identifiant de lot,
une fois les opérations du lot terminées. CAB restaure la base attestée.
Les RUNs retenus préparent un lot révisé et qualifient à nouveau le
portail actif avant de reporter. En cas de retour perdu, relire le lot
et reprendre la même action avec le même identifiant. Le journal de
bascule et le témoin HTTP gardent la cible protégée tant que l’effet ne
peut pas être réconcilié.

### Accès aux sources du paquet actif TED

Pour un fichier du projet appartenant au propriétaire non privilégié, CAB vérifie d’abord les droits de lecture et d’écriture du codeur sur le fichier et ses droits d’écriture et de traversée sur le répertoire. Il utilise ensuite le propriétaire pour les opérations source du prévol et du report du paquet actif. Les réservations, les empreintes et le mode du fichier sont contrôlés par les mécanismes existants.

Après un refus de droits, CAB permet de relancer le prévol du même RUN si aucun travail ni effet n’a commencé et qu’aucune réservation n’est détenue. Une nouvelle autorisation administrative revalide le manifeste et les préimages du paquet sur le même ensemble de fichiers et d’empreintes finales. Le refus précédent reste journalisé.

## Reprise de fin de session

Pour préparer la clôture du RUN initial sur les preuves de sa reprise liée,
l’administrateur local appelle `run.inspect_close_recovered_development`
puis `run.close_recovered_development` avec l’empreinte obtenue et une
demande stable. CAB contrôle les reçus, les chemins et les critères du même
SID. Avec `run.recovered_development_stage`, l’administrateur ouvre et
valide chaque passage restant dans l’ordre. Le dernier passage clôture le
RUN initial et conserve les reçus précédents. Aucun effet de publication ou
d’installation n’est émis.

L’archivage final d’une session à douze étapes exige les douze couples de
reçus d’ouverture et de validation, y compris les étapes dispensées.
L’archivage OpenSpec du change intervient à l’étape 9 du cycle.

Après une clôture attestée, CAB réévalue l’index privé du même RUN. Il vérifie la provenance des écritures, l’archive, l’identité de l’index et les protections d’effets, puis enregistre une restitution idempotente. Le mode Git suit `core.filemode` et le mode POSIX observé reste dans la preuve. Une divergence reste visible dans l’évaluation de la clôture. L’archivage de session suit la politique autorisée par le développeur.

Une livraison cumulée peut enrichir des fichiers présents dans un index clos. CAB vérifie alors le reçu de livraison, l’égalité avec la copie locale et une fusion exacte des blobs à partir de la base privée. Le journal de version utilise le rapprochement de l’entrée du change et de son historique indexé. La preuve se calcule en lecture seule.

## Réconciliation du paquet après un report TED

Un report TED qualifié peut laisser le portail actif sur une génération plus récente que le contenu du paquet de même version. Le prévol identifie cet état lorsqu’un reçu du projet, le manifeste de référence et les empreintes des fichiers et du consommateur concordent. Une divergence étrangère au reçu garde son diagnostic d’intégrité.

La réconciliation s’effectue par une livraison contenant les sources reportées et les migrations déjà appliquées, suivie de CABU. La finalisation et la réutilisation d’un reçu CABU revérifient les empreintes Python et Web réellement installées avant de confirmer l’activation. Les migrations sont vérifiées sur le service après installation.

Un rapprochement Git sans conflit peut être appliqué sur aperçu même lorsque
le worktree conserve des fichiers locaux. Le RUN peut ensuite réaligner un
prévol Web inutilisé avec `ted_host rebase` et l’empreinte du reçu antérieur.
CAB vérifie l’adaptateur, la nouvelle version active et son point de
restauration sous les réservations de la cible. Une édition déjà engagée ou
une bascule enregistrée protègent le prévol précédent. Le candidat renouvelé
porte un identifiant propre. L’atelier monte en lecture seule ce répertoire
privé du RUN après les mêmes contrôles de chemin que pour le candidat initial.

Si la génération Web a changé à version et marqueur identiques, ce même
parcours renouvelle un prévol inutilisé avec les chemins déjà cadrés.
Le build de référence doit reproduire les ressources servies, les préimages
doivent concorder et les empreintes du runtime et du schéma contrôlés doivent
rester identiques. CAB conserve le reçu initial et le déploiement en service.

Un RUN direct CICD peut reprendre l’index PENDING du même change et de la même
session après un RUN de développement bloqué. CAB vérifie le commit de base,
les empreintes des écritures et l’absence d’effet Git avant de copier les
sources dans le worktree. Le reçu de préparation conserve les empreintes
initiales et identifie l’index réutilisé.

### Reprise TED Web après restauration

Le retour arrière Web rétablit le service et conserve les fichiers édités
dans l’atelier privé. Après activation vérifiée d’un paquet plus récent, la
commande `rebase` accepte `after_restore=true` pour rouvrir le prévol du
même RUN au passage d’implémentation, avec le reçu précédent et les baux
recouvrés. Une restauration stateful interrompue entre le reçu du contrôleur
et l’enregistrement du parcours peut être rapprochée par son journal exact.
La nouvelle révision doit repasser la qualification avant tout report.

### Reprendre un RUN direct clôturé après restauration TED Web

Après un échec de recette, une restauration TED confirmée et une clôture
bloquée avant publication, l’administrateur local utilise
`run.inspect_restored_ted_recovery` pour obtenir l’empreinte des preuves,
puis `run.resume_restored_ted_recovery` avec `project_id`, `run_id`,
`evidence_digest`, un `request_id` stable et la référence `authorization`.
CAB exige une source, un index et des reçus concordants, sans opération
incertaine ni réservation active. Il conserve le reçu de clôture et retourne
le passage 6 du même RUN. L’autorité du RUN y reprend les réservations,
actualise au besoin le worktree et utilise `ted_host rebase` avec
`after_restore=true`. À paquet inchangé, la révision restaurée doit
correspondre exactement au nouveau prévol. La nouvelle génération exige ses
propres vérifications. Aucune restauration ou livraison antérieure n’est
réémise.

### Remédiation d’une livraison CICDF avec artefacts


Une construction peut échouer après le commit local et avant tout envoi.
Lors de la reprise du même reçu, CAB compare chaque forge à ses références
d’admission pour un envoi vierge, ou à celles de son reçu pour un envoi
terminé. CAB répète ce contrôle avant la remédiation. Les protections du
candidat qualifié et de l’envoi atomique restent applicables.

### Reprise CICDF avant effet après préparation tardive

Lorsque le reçu réconcilié prescrit la réouverture de la publication, CAB
revalide le changelog attesté de la tentative concernée, son index et la
preuve avant effet. Une preuve concordante rend le bail d’écriture du
changelog inutile. Une demande d’attribution d’archive sans provenance
vérifiable reçoit un refus explicite.

Le contrôle du changelog lit l’index privé sans rafraîchir son cache de stat.
Pour une ancienne admission, un écart d’empreinte brute peut être rapproché
si le plan du reçu correspond à l’index courant, si la référence de
conservation concorde et si CAB reproduit les plans complets. La preuve
conserve les deux empreintes et les contrôles d’absence d’effet.

L’admission et le worker construisent le plan Git avec les mêmes options
de rapports. Pour une ancienne admission dont les options diffèrent, CAB
recalcule le plan effectif et l’instantané d’admission historique. La reprise
avant effet exige la concordance des deux preuves, une révision inchangée
dans ce cas historique et les autres gardes du reçu original.

### Reprise de release CICDF après initialisation automatique du jalon projet

Sur l’hôte du RUN d’origine, un administrateur local appelle
`cab call session.delivery.policy --admin` avec un objet JSON sur l’entrée
standard. L’action `inspect_project_state_release` prend `project_id`,
`run_id` et `delivery_id`. L’aperçu identifie le reçu, la release, le jalon
attesté, les digests et les références vérifiées. Il rend
`expected_digest` sans lancer de publication.

Pour appliquer un aperçu revu, utiliser `resume_project_state_release` avec
les mêmes identifiants, `expected_digest`, un `request_id` stable et la
justification dans `authorization`. CAB relit les preuves sous verrou.
Le reçu de reprise conserve le plan figé et l’échec initial. Après perte de
réponse, consulter la même demande sous le même identifiant et avec les mêmes
paramètres. Toute émission incertaine garde sa protection.

Le parcours concerne une livraison d’image Docker dont une release est arrêtée
à la configuration et dont les autres releases sont confirmées. La reprise
utilise les artefacts et références acquis puis enchaîne les vérifications et
le retrait de l’index du RUN.

Lorsque le reçu est passé par une reprise postcommit native, CAB rapproche
l’intention de reprise avec les marqueurs conservatoires et l’effet Git du
commit courant. Le commit précédent et le reçu d’échec restent traçables.
Une marque d’émission ou un effet indéterminé interdit la reprise ciblée.

### Réconciliation d’un verrou statistique devenu obsolète

Sur l’hôte du RUN en cours de clôture, utiliser l’administration locale
`cab call statistics.superseded.inspect --admin` avec un objet JSON sur
l’entrée standard. Les champs sont `project_id`, `run_id`, `job_id` et
`delivery_id`. L’aperçu vérifie l’arrêt de l’écrivain, l’attestation de
publication postérieure et la concordance des deux rapports. Il rend
`expected_digest` sans modifier le projet.

Après validation de l’aperçu, appeler `statistics.superseded.apply` avec
les mêmes identifiants, `expected_digest`, un `request_id` stable et la
justification dans `authorization`. Le reçu sépare la libération du verrou
du résultat historique `UNKNOWN`. Une réponse perdue se traite en relisant
la même demande avec les mêmes paramètres. CAB peut alors poursuivre la
clôture du RUN et produire son reçu terminal en conservant la livraison.

### Modèles publics dans un prévol TED Web

Le renouvellement du prévol après une mise à jour vérifiée peut inclure des
fichiers supplémentaires déjà cadrés pour le RUN. CAB transfère les éditions
du candidat précédent après comparaison des préimages et des empreintes. Le
renouvellement intervient avant une bascule ou une qualification active.

Un RUN peut déclarer les fichiers Markdown de `integrations/templates/` comme
lot de modèles publics. CAB prépare une copie contrôlée du worktree, recalcule
les empreintes au montage puis au report et place le lot dans la même révision
réversible que les ressources Web. Le répertoire interne du lot est exclu du
service HTTP des fichiers statiques. Les API du portail conservent leurs
contrôles d’accès.

### Compléter un prévol Web TED avant effet

Au prévol, l’autorité du RUN peut appeler `ted_host` avec l’action
`amend_preflight`, l’empreinte `digest` du prévol courant, un `request_id`
stable et les nouveaux chemins cadrés dans `files`. Le paramètre
`stateful=true` permet d’inclure un contrôleur vérifié pour le runtime.
CAB vérifie les réservations, la version, les préimages et le déploiement
observé. Le cadrage existant autorise cette opération sans nouvel accord.
Une édition, une préparation de bascule ou un effet indéterminé interdit
cet amendement. La même demande relit le reçu initial.

### Maintenance POSIX des projets

L’installation du paquet conserve le JSON existant. Les quatre réglages
apparaissent avec leurs valeurs par défaut. La veille ne modifie les
arborescences qu’après l’enregistrement de cette politique sur les racines
explicitement configurées. Le créneau aléatoire de la réconciliation quotidienne
est conservé par date UTC dans l’état privé de CAB. Le bouton de
réactualisation rejoint la passe en cours ou lance immédiatement une passe
avec la politique enregistrée. Les métadonnées Git, les ressources privées protégées, les liens et
les montages imbriqués restent exclus.

### Adaptateur TED avec migration PostgreSQL

Le prévol `active-web` avec `stateful=true` requiert une définition d’adaptateur étendue par `stateful.socket` et `stateful.target`. Le socket Unix doit appartenir au compte serveur CAB, sans accès groupe ou autres et sous des répertoires de confiance. La cible désigne le périmètre de déploiement et de données que le contrôleur protège. Les fichiers de runtime et de migration à éditer doivent faire partie des entrées publiques déclarées. Un nouveau fichier est admissible sous un répertoire d’entrée déjà déclaré.

Le contrôleur de l’hôte expose cinq opérations JSON par POST sur `/v1/preflight`, `/v1/prepare`, `/v1/apply`, `/v1/restore` et `/v1/status`. CAB transmet la cible et, après le prévol, une identité d’opération stable. La préparation reçoit aussi la révision source, l’empreinte Web, les fichiers édités dans la table `files` (`content` et `sha256` par chemin) et les empreintes initiales. Elle établit le plan et ses empreintes sans modifier le service actif. Le contrôleur ne peut admettre qu’une migration additive et réversible, avec une protection de la cible et un retour ciblé qui préserve les données préexistantes. Le contrôle des fichiers pouvant être déployés et exécutés sous une identité privilégiée reste à la charge de l’administrateur du service.

Le reçu contient `target`, `operation`, `state`, `runtime`, `schema` et `migration`. Les empreintes sont des SHA-256 et `migration` vaut `postgresql-additive-reversible`. Le prévol renvoie `BASELINE`, puis le contrôleur expose `PREPARED`, `PENDING`, `APPLIED` ou `RESTORED` pour la même opération. Le témoin HTTP du consommateur ajoute `runtime` et `schema` à l’empreinte Web habituelle. Le contrôleur maintient la protection après interruption et expose l’état constaté. Le prévol refuse une cible dont la restauration ne peut pas être prouvée.

Le paquet CAB supervise un contrôleur sur `/run/cab/ted-stateful.sock`, dans un processus distinct de l’API. Il journalise la préparation et l’émission sous `/var/lib/cab/ted-stateful/`. Avec `stateful.managed=true`, CAB clôt le reçu du contrôleur par `/v1/complete` après report ou restauration vérifiée.

Pour chaque cible gérée, l’administrateur déclare l’exécutable de confiance dans `/etc/cab/ted-stateful.d/<cible>.json` sous la clé `executable`. Le programme reçoit l’action comme argument et la requête JSON sur son entrée standard. Il renvoie `state`, `migration`, `runtime` et `schema`; le contrôleur ajoute l’identité de cible et d’opération. Le processus qui pilote le runtime et le rôle de migration est choisi par l’administrateur. Son action `status` doit relire les effets et rendre les preuves du service actif, y compris après un redémarrage du contrôleur.

Pour le portail CAB, la cible intégrée est `cab`. Elle utilise le témoin `/ted-actif/empreinte-migration/` et les sources publiques du Web et du runtime. Le moteur établit un plan hôte vérifiable à partir du mandat TED initial et des fichiers du candidat.

Pour le portail installé et attesté, CAB livre aussi l’adaptateur `cab-postgresql`.
Son prévol observe les fichiers chargés, le service HTTP et le schéma courant
de la base PostgreSQL locale. À la préparation, CAB transmet le plan
déclaratif du RUN via le contrôleur Unix de confiance. Pour les anciennes
requêtes, l’adaptateur peut lire le plan privé dans `/etc/cab/ted-stateful.d/plans/`. Le répertoire et les
fichiers appartiennent au compte du contrôleur. Chaque fichier porte le
SHA-256 du JSON canonique d’`identity` suivi de `.json`. Ce JSON contient
`project`, `run` et `generation`, avec clés triées et sans espaces.
Le fichier contient `identity`, `files` (chemin source vers SHA-256),
`migration` (nom Django) et `operations`. Un plan est pris en charge
uniquement si ses empreintes correspondent au candidat TED.

Les opérations déclarées sont `add-columns` et `create-table`. Chacune
désigne une table publique, les colonnes et types pris en charge par
l’adaptateur et le booléen `electric`. La création désigne aussi
`primary_key`. Pour une projection existante, la publication Electric doit
couvrir les colonnes ajoutées. Pour une nouvelle projection, CAB enregistre
la table dans la publication. Le prévol et la préparation laissent le schéma
en place. L’application agit sur la base de l’hôte. L’inverse protège les
tables peuplées et les valeurs écrites dans les nouvelles colonnes.

Une opération `create-table` avec `electric: true` peut déclarer
`derived_projection: true` pour une projection entièrement reconstruisible.
Seule cette table est publiée avec l’identité de réplication intégrale. Une
opération `add-columns` peut désigner des colonnes ajoutées et reconstruisibles
par `derived_columns`. L’inverse peut retirer ces objets après remplissage.
CAB verrouille les tables concernées et vérifie le schéma attendu avant la
mutation. Une divergence ou une valeur renseignée dans un autre objet protégé
bloque l’inverse. Pour une projection dédiée, la table métier conserve sa
configuration de publication et ses droits.
Les adaptateurs externes enregistrés continuent à utiliser leur définition
et leur contrat propres.

Avec l’adaptateur `cab-postgresql`, le précontrôle signale les clés
`postgresql:ted:<table>` manquantes avant de préparer la bascule. Pour un
candidat déjà édité, le propriétaire natif du RUN peut appeler
`ted_host` avec l’action `amend_postgresql_resources` et les arguments
`request_id`, `digest` (empreinte TED), `plan` (migration et opérations)
et `authorization` (référence de l’accord explicite). CAB déduit les clés
du plan et conserve le candidat. Une demande identique restitue son reçu.
Toute application émise ou opération incertaine protège le cadrage.
Après l’amendement, réserver la ressource dans l’étape de travail puis
construire le même candidat avec le plan vérifié.

Après un report TED Web et avant publication, le propriétaire du RUN peut
revenir à l’étape 6 et appeler `ted_host` avec l’action `reopen_reported`.
Il transmet `request_id`, `digest` du report et `authorization`.
CAB exige les mêmes réservations de déploiement. Il reconstruit un candidat
privé à partir du worktree reporté ou du dépôt de la nouvelle base CABU
attestée. Les octets reportés et le schéma acquis sont revérifiés. Les
migrations dont les fichiers sont réintégrés restent enregistrées dans
PostgreSQL. La nouvelle construction est réalisée sous le même schéma
et la publication exige les nouveaux reçus de qualification.

Pour une génération Web et runtime CAB active avant report, une installation
CABU attestée de version supérieure permet au propriétaire de reprendre
à l’étape 6 avec `ted_host rebase_active_after_cabu`. Le propriétaire transmet
la révision TED précédente sous `digest`, un `request_id` stable et la référence
de l’autorisation. CAB relit l’ancien témoin, la copie privée des sources, le
journal de restauration et le reçu du paquet. Le schéma doit être identique.
Le reçu du contrôleur est conservé dans l’ancien emplacement avant la
libération de son opération. Le candidat reconstruit possède son propre
emplacement de restauration. Le RUN reprend ensuite les validations, la bascule
et le report ordinaires.

Si une migration TED additive est déjà attestée et appliquée avant le report,
CABU vérifie l’inscription Django et le schéma acquis. Un fichier du
candidat absent du manifeste est conservé dans le point de restauration,
avec sa preuve, si son retrait de l’inventaire public restitue exactement
le paquet signé. Les migrations nouvelles du paquet demandent un parcours
distinct lorsque cette protection est active. La reprise du même RUN
réintègre le fichier attesté. Elle contrôle son acquisition en lecture seule
et maintient le point antérieur et les données acquises.

La migration `0088_change_pins` ajoute `change_pin_projection`. Le plan TED
de l’épinglage accorde la lecture à Electric et ajoute la table à
`electric_publication_default` dans la même transaction que sa mise en
service. Sur une installation préparée séparément de ce plan, inscrire
également la table dans la publication avant de servir la projection.
Le retour TED refuse de retirer la table tant qu’elle contient des épingles.

Après un retrait d’archive, l’étape Nettoyage préserve l’atelier tant que
les preuves de la révision résultante restent à renouveler. Les actions
`preparer-requalification` et `requalifier` recréent au besoin l’atelier
du même RUN et exécutent les contrôles exacts de son contrat. Pour TED Web,
la préparation vérifie les sources reportées et le témoin actif sur la
même génération. Le retrait et l’activation antérieurs restent attestés
par leurs reçus.

Après une livraison intermédiaire attestée, la reprise d’un journal local
à bail expiré rapproche le brouillon historique, la tête Git publiée
et la copie de travail. L’aperçu conserve les anciennes empreintes.
Le RUN reprend la version actuelle attestée et se requalifie avant
la clôture. Le plan du journal est recalculé à partir du rapprochement,
même si son périmètre Git est identique. Lors d’une autre avance du projet,
l’aperçu `refresh-shared-delivery` recoupe le nouveau reçu et le brouillon
conservé avant de reprendre le Nettoyage du même RUN. Si une génération TED Web différente est servie, CAB
reconstruit la référence dans l’atelier et recoupe le témoin HTTP.
Cette reconstruction ne modifie pas les ressources actives.

Un RUN clos dont l’index Git privé est encore ouvert peut demander
l’aperçu `release-closed-session-index`. CAB vérifie le reçu terminal,
la référence de l’index et le contenu local ou publié. L’application du
même aperçu libère cet index en conservant son instantané. Le contrôle
d’archivabilité du RUN s’applique ensuite séparément.

La publication CICDF intervient après le report attesté. L’installation
du paquet publié suit son mandat de mise à jour et son propre reçu.

Le paquet Debian distribue NCP et NCPP avec l’index des prompts. Après
installation, vérifier leur résolution en mode direct et piloté ainsi
que les révisions DOP/DOPP servies par le catalogue.

Le paquet Debian dépend de `inotify-tools`, qui fournit les outils de surveillance inotify. CAB utilise également l’API inotify du noyau directement.

La gestion des tokens de forge dépend du paquet Debian `systemd` (au moins 250), qui fournit `systemd-creds`. Les tokens sont conservés chiffrés dans PostgreSQL à l’aide du TPM local `/dev/tpmrm0` ; les fichiers `config/<forge>.token` restent les sources locales en clair demandées par l’administrateur. Sans TPM accessible, CAB refuse le chiffrement et ne bascule pas sur une clé logicielle.

La migration additive 0025 crée la projection Electric de la version CAB. L'entrée `cab` de la table `configuration` est synchronisée depuis le fichier système ; une sauvegarde est requise avant migration.

La migration additive 0076 crée la table `administration`. L’amorçage et la mise à niveau inscrivent cette table dans la publication Electric. Le service alimente la ligne des projets depuis `/etc/cab/cab.json`. Le retour de migration retire la table et sa participation à la publication. Le fichier reste disponible pour la version antérieure.

La migration additive 0018 crée le catalogue `agents` et initialise les trois agents existants. Sauvegarder la base avant migration ; le retour de migration supprime cette table et ses entrées.

La migration additive0017 ajoute les contrôles natifs durables et l'incertitude
explicite des relais. Le daemon Codex reste supervisé par son fournisseur ;
`cab native-prepare` prépare son endpoint par compte sans déclarer un client
stdio raccordé. Reprise initiale et limites : docs/platform-operations.md.

CAB porte désormais le cycle statistique complet : STATISTICS.md locaux maîtres,
PG projection et historique, catalogue de tous les changes, inotify et rattrapage
aléatoire12–24h. Rapports individuels/globaux générés par le service, sans LLM ni
verrou fichier. Contrat et champs : docs/sgs-schema.md. Les descriptions2.x des
moteurs SGS autonomes ci-dessous sont historiques et ne sont plus applicables.

L’installation applique la migration additive du catalogue Changes. Le proxy
Electric limite les Shapes aux colonnes publiques de `changes`. La migration peut être
inversée après retrait de la publication de cette table. Les déclarations
OpenSpec locales permettent de reconstruire le catalogue.


Les statistiques du change utilisent des périodes début/fin par RUN/SID : un
contexte actif par SID, bascule autonome, agrégation multi-RUN/multi-sessions
sans totaux partagés. Couverture incomplète : N/A, pas de rétroactivité. Parcours
et limites dans docs/platform-operations.md et docs/sgs-schema.md.


Installer les dépendances frontend verrouillées avec `npm ci` dans
`frontend`. Préparer les dépendances Python3.13 de `packaging/python-lock.txt`
et extraire l’image Electric figée dans `output/package/electric-public`.

La fabrication Debian native via CAB utilise `build/debian-package.json`.
Pour la recette qui installe le manifeste du runtime CAB, le constructeur
invoque `packaging/prepare.py` dans un dossier temporaire sous l’identité POSIX
du projet. La préparation compile le frontend, copie les sources Python et
génère le manifeste pour la version demandée. Elle utilise les dépendances
préparées de `output/package`. Elle peut aussi être lancée en amont par
l’interpréteur et le Node déclarés dans `DEVOPS.md`, avec `--node` et
`--expected-version`. Aucun secret de compte n’entre dans ces contenus.

La construction vérifie le paquet assemblé avant de le placer dans `dist/`.
La publication vérifie la version et les empreintes des contenus Python, Web
et des archives depuis le descripteur de fichier utilisé pour le transfert.
CABU effectue son propre contrôle avant APT.

La corbeille du catalogue utilise la configuration POSIX des projets
existante. Pour effacer également le dossier, le compte propriétaire du
projet doit pouvoir supprimer son arborescence et retirer la racine de son
dossier parent. Un point de montage interdit l’effacement de cette racine.
Le parcours ne requiert aucune migration de schéma.

Dans la Fabrique d’un projet, la construction et l’inventaire Docker utilisent
la configuration locale. La Fabrique et la CI/CD cherchent `dockerfile` en
priorité, puis `Dockerfile` s’il est absent, à la racine du contexte utilisé,
y compris dans un instantané Git. Docker reçoit le chemin du fichier contrôlé.
Un fichier prioritaire inadmissible met fin à la construction. Si les deux
noms sont absents, la Fabrique indique les noms attendus avant tout appel à Docker.
Une construction réussie applique à la même image
`latest` et la version du projet sans préfixe `v`. La publication reprend
l’identifiant de l’image versionnée et valide les réglages de la forge choisie.
Le registre GitLab accepte un nom d’hôte avec un port facultatif.
Forgejo, GitHub et GitLab acceptent la republication sous un tag existant.
L’éditeur de configuration du projet expose deux politiques indépendantes.
`PROJECT_DEBIAN_RETENTION` s’applique par nom de paquet et architecture.
`PROJECT_DOCKER_RETENTION` s’applique à l’image publiée dans le registre.
Ces règles s’exécutent après confirmation sur la forge, pour les publications
manuelles et natives de livraison.

`0` (ou une valeur absente) conserve tout. `3` conserve trois versions,
publication courante comprise. `365D` conserve les versions âgées d’au plus
365 jours. `3,365D` conserve toutes les versions couvertes par l’une ou
l’autre garantie et `0,700D` applique seulement la durée. Une durée protège
aussi les artefacts dont la date est inconnue. CAB conserve toujours la
publication courante et son alias Docker `latest`.

Sur GitHub, un manifeste peut porter plusieurs alias. CAB protège le manifeste
dès qu’un alias doit rester. La rétention Debian retire les pièces jointes de
la série ou leurs liens sur GitLab. Les autres artefacts, releases et tags Git
restent disponibles.

En cas de refus ou d’échec, l’Overview de la Fabrique indique les étapes
observées, les causes reconnues et le code de sortie lorsqu’il est disponible.
Les diagnostics de configuration indiquent les clés et lignes concernées
sans afficher leurs valeurs.

Pour Debian comme pour Docker, le détail de la Fabrique présente aussi les
constructions réussies. Il combine les demandes manuelles avec les étapes
de construction CICD et CICDF, indique la provenance du reçu et conserve
la visibilité des demandes manuelles actives ou indéterminées.

Le parcours de migration majeure est décrit dans [docs/postgresql.md](docs/postgresql.md).

Le paquet installe /usr/bin/cab, /usr/lib/cab (moteur, clients, Electric et
plugins), l’unique unité cab.service et la documentation. PostgreSQL est une
dépendance indépendante (métapaquets postgresql et postgresql-common) ; les runtimes publics sont vérifiés et extraits hors
réseau à l’installation. Les scripts de maintenance arrêtent à frontière sûre,
migrent uniquement une base déjà initialisée, redémarrent et vérifient le même
reçu. Un effet incertain n’est pas réémis. Une première installation reste en
mode Web bootstrap ; le parcours authentifié crée la base et ses tables.

Sur PostgreSQL localisé, `cab` reçoit `lc_messages=C` uniquement
dans la base CAB. Electric 1.8.1 utilise le libellé anglais de PostgreSQL pour
reconnaître le slot persistant existant au redémarrage. La mise à niveau vérifie
le slot avant de démarrer CAB. En cas de `electric-replication-slot-incompatible`,
examiner sa base, son plugin, sa persistance et son état WAL avant toute reprise.
Le paquet conserve le slot et le stockage des abonnements lors de ce refus.

`cab` possède la base CAB et ses objets applicatifs. Il sert aux connexions
Django, aux migrations, à `pg_dump` et à Electric dès le premier démarrage.
À la mise à niveau, l’installateur renomme `cab_app` en place avant de mettre
à jour la configuration. Les droits, les données, la publication et le slot
sont conservés. Une collision sur le nom `cab` bloque la conversion. Un
ancien vérificateur de mot de passe MD5 est converti en SCRAM avec le même
mot de passe. Les rôles historiques requis par les migrations restent sans
connexion ni réplication.

Avant le renommage, PostgreSQL attend jusqu’à trente secondes la fermeture
des connexions aux anciens rôles. Si une connexion persiste, le paramétrage
renvoie `postgres-cab-legacy-account-in-use` et garde la connexion intacte.
Après sa fermeture, reprendre le paramétrage Debian en cours.

Avant le transfert des propriétaires, l’installateur conserve le dump du
cluster et la configuration de la version précédente dans le répertoire
privé `postgresql-migrations/before-account-rename` de l’état CAB.
Pour préparer un retour hors ligne après conversion, vérifier le SHA-256 de
`cluster.sql` avec `manifest.json`. Initialiser un cluster isolé de même
version avec le superutilisateur `postgres`. Dans une copie privée du dump,
omettre uniquement la ligne `CREATE ROLE postgres;` car le rôle initial
existe déjà. Restaurer la copie avec `psql -X -v ON_ERROR_STOP=1` sous
`postgres`, puis valider l’accès avec le `cab.json` sauvegardé et l’ancien
paquet. Cette restauration revient au point de sauvegarde. Un slot logique
n’est pas inclus dans le dump et Electric doit resynchroniser ses abonnements
sur le cluster restauré. Un échec avant le commit SQL laisse les anciens
propriétaires et attributs de connexion en place.

Les plugins CAB/CCAB/CABU/CICD distribués par le catalogue viennent désormais de
integrations/codex ; commandes minimes sous integrations/commands. Les anciens
plugins du répertoire plugins restent sources historiques et ne sont plus les
payloads distribués par ce catalogue. La présence de source ou d’un .deb ne
prouve pas l’activation ; qualifier séparément paquet, API, MCP et systemd.

La distribution CAB crée ses nouveaux fichiers et répertoires en 0770 et
reste compatible avec les anciens modes lorsque les droits et les invariants
du protocole le permettent. La qualification couvre notamment les canaux
inter-UID, les états de continuité et les reçus sous umask restrictif.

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


Le paquet inclut la référence session-coordination-adapter.md et la
découverte des capacités. Sa qualification CLI et native isolée ne prouve
pas à elle seule le chargement des prompts par un agent consommateur.

La qualification de la clé HMAC couvre `0770` avec groupe vérifié, la
compatibilité des clés privées et le refus des droits ouverts aux autres comptes.

Le paquet source 2.5.0 comprend les scripts de boîte de dépendances et leur bibliothèque
Python standard. Leur présence dans le paquet ne démontre ni l'activation de
l'interface. La notification native a été qualifiée sur serveur Codex isolé,
distinctement des essais de distribution et de l'activation utilisateur.

La qualification de la projection compare ses résultats et sa durée sur un inventaire en lecture seule ; la durée d’une bascule réelle est vérifiée séparément.

La qualification de reprise contrôle la cohérence magasin–journal, la protection des RUN pairs et la disponibilité des services après un refus de projection.

La qualification du nettoyage SGS comprend le refus d’un RUN actif, la préservation des autres changes et du rapport source, ainsi que l’absence de réimport des anciens relevés.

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

Complément2.4.3 : un gros plan utilise des références candidates privées ;
ne pas ouvrir, supprimer ou éditer ces fichiers pendant APPLYING. Le helper
vérifie leurs empreintes, reprend les cibles déjà appliquées et les retire
après preuve avant de remettre les services en ligne. Aucun backup métier
antérieur n’est créé par ce mécanisme.

Complément2.4.2 : après restauration des services avant projection, utiliser
recover-preparation sur le même reçu avec la version runtime explicite. Cette
étape recapture les PID vérifiés ; elle ne déclare ni purge ni CABU global.

Reprise2.4.1 : préserver le reçu d’effacement et les fichiers déjà appliqués.
Qualifier le helper propriétaire compatible avec le protocole existant, puis
terminer la phase critique avec le client correspondant aux processus chargés.
Le bilan CABU global reste distinct et vérifie ensuite toutes les versions.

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
| 3. CCAB | File persistante et plugin/skill/commande. FIFO par défaut, lots de cause commune justifiés et réservés, coordination ciblée avec les déclarants y compris entre projets et résolution individuelle. Correctif code ou documentaire sous SCM/version/CI-CD/CABU ; réponse possible sans correctif avec limites. Après réponse et résolution, nettoyage individuel ou par lot sans attendre les autres entrées ; CCAB ne sert pas d’archive. Aucun nouveau chat imposé. |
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

## Déploiement et qualification cible

Installer les services `cgpt-approval-bridge-sgs.service` et
`cgpt-approval-bridge-ccab.service` avec leurs scripts, les collecteurs autorisés,
le plugin CCAB et sa commande, ainsi que le jeu CAB/CABU/SGS cohérent. Les
services sont démarrés explicitement ; leur permanence n’impose pas une
activation automatique au login. Le mode direct doit fonctionner sans OpenCode.
Chaque compte reçoit uniquement les sources et emplacements qu’il est autorisé
à lire ; aucun secret n’est copié dans une commande ou un rapport.

Le point d’entrée broker reste `src/cgpt_approval_bridge_server.py`. Le paquet
complet2.4.0 inclut aussi router/journal, reporting CCAB/SGS, lanceur d’atelier,
worker d’effacement propriétaire, ses modules MJS communs et le contrat JSON.
CABU vérifie tous ces fichiers avant de confirmer une activation ; les trois
modules historiques seuls ne suffisent plus à qualifier une nouvelle livraison.

La qualification minimale couvre les deux UID et les pairs lors du nettoyage,
la reprise sur reçu, SGS et sa déduplication/chronologie/import, FIFO/lots CCAB,
les ateliers isolés, les validations, le mode direct, les vues du Web Monitor et
la suppression d’archives par le développeur. Une campagne générale répétée
n’est pas imposée lorsque les contrôles ciblés suffisent.

La livraison SCM se termine par la commande DIU de CI/CD définie par le prompt
résolu depuis DEVOPS.md ; elle réalise commit, version et publications. CABU
est ensuite exécuté et ses versions actives sont revérifiées. Aucun lancement
sur la seule présence des fichiers, aucune migration aveugle ou nouvelle
transaction destinée à masquer l’échec d’un reçu existant.

## Références héritées et compatibilité antérieure

## Adoption privée prouvée — CAB2.3.7

CABU reprend un registre cible privé sans manifeste seulement si ses octets
et les fichiers runtime connus correspondent à l’inventaire source validé
du même reçu. Sources et données existantes restent intactes ; un écart
conserve les deux états. L’adoption est liée au reçu, protégée par autorité,
idempotente et revérifiée après copie. Aucun droit implicite au démarrage.
Voir [la procédure](plugins/cab-approval-bridge/skills/approval-bridge/references/component-update.md).

Compatibilité carrier2.3.6 :512stages maximum,16Mio inchangés. Après utilisation
au-delà128entrées, un ancien lecteur peut refuser le registre ; reprise en
avant qualifiée requise, sans restauration d’un ancien état métier.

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
Le marqueur privé quarantineProbeFor est additif dans le registre3.3. Après
son utilisation, un ancien lecteur strict peut refuser le registre : privilégier
la reprise en avant qualifiée, sans restaurer un ancien état métier.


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


## 1. Objet

Ce document définit le cadrage de construction, d'installation, de packaging et de distribution de CAB. Il complète `PROJECT.md` et `TECHNICAL.md` sans reprendre leur contenu.

### Distribution courante 2.3.2

Le paquet, les trois modules broker, tous les modules Node/Python, unités systemd et commandes partagent la version 2.3.2. Le bootstrap `/CAB start` utilise `GET /api/identity` pour vérifier version et workspace sans charger les RUN du snapshot complet. Les commandes `/CAB`, `/CABU` et `/SGS` sont distribuées ; le fichier `cab.md` et l’invocation `/cab` sont retirés. `/CABU` délègue à `/CAB update`, qui prépare à chaud et ne bascule que les briques nécessaires, avec vérification des versions et de la continuité. Un jeu conforme ne redémarre pas. Aucune activation au login ; OpenCode demeure ouvert.

Le contrôleur persiste chaque décision terminale avant une réponse native. Au
redémarrage, la restauration d’une approbation exige la demande et la décision
natives terminées et leurs identités et empreintes exactes. Si la permission
reste pendante, la permissionId/callID et l’outil `running` non exécuté doivent
être confirmés par deux lectures avant la continuation du même `once`. Si elle
a disparu, le contrôleur exige un journal V2 complet avec watermark `log.synced`.
Une réussite terminale unique et corrélée clôt l’opération sans rejeu ; toute
erreur ambiguë, absence ou divergence reste `UNKNOWN` et conserve l’accès
protégé. Le journal ne contient pas la preuve `permission.replied`.
Les ensembles complets compatibles d’un même RUN sans recouvrement peuvent
avancer indépendamment.

Une notification `request_validation` Code Mode peut précéder la fin de son
wrapper `execute`. Le contrôleur admet un appel natif unique exact visible comme
`running` ou `completed`, avec `executed=false` et des métadonnées non tronquées.
Dans un wrapper terminé, seul un identifiant variable au champ racine
`requestId` peut être lié à l’input natif unique ; les autres champs restent
littéraux. La comparaison ignore l’ordre des clés d’objets mais conserve les
valeurs et l’ordre des tableaux. Toute autre expression dynamique, divergence,
appel supplémentaire ou troncature reste refusée. Un accès restauré non
recouvrant ne bloque pas l’enregistrement de la validation. La décision et
l’accès restent séparés ; aucune permission n’est créée avant l’approbation
explicite.

OpenCode V2 est la seule version prise en charge. Les appels HTTP utilisent
`/api/...` avec Basic Auth sous l'utilisateur fixe `opencode`. Configurer le
serveur V2 avec `OPENCODE_PASSWORD`. Avant le démarrage des unités CAB, provisionner
le même mot de passe configuré sur OpenCode dans
`~/.config/cab-approval-bridge/opencode.password`, fichier régulier détenu
par l'utilisateur et protégé des autres comptes (`0770` ou ancien mode compatible). Les unités
le reçoivent par `LoadCredential`; le secret n'est pas une variable d'unité.
Le client vise `127.0.0.1:4096` ; `0.0.0.0` est uniquement une adresse de
bind du serveur.

## 2. État actuel de la distribution

CAB est actuellement un dépôt source autonome comprenant le broker Python, les
plugins Codex `CAB` et `CABU`, leurs skills, les commandes
versionnées `/CAB` et `/CABU`, ainsi que les scripts Node.js de contrôle
et de supervision.

Aucun Dockerfile ni format de paquet système n'est actuellement défini dans les sources CAB. Une image Docker ou un paquet Debian ne constitue donc pas encore un mode de distribution du projet.

## 3. Arborescence de distribution

```text
CAB/
├── .agents/plugins/marketplace.json # marketplace Codex distribuable
├── plugins/cab-approval-bridge/      # plugin Codex distribuable
│   ├── .codex-plugin/plugin.json
│   ├── skills/approval-bridge/SKILL.md
│   ├── skills/approval-bridge/references/ # noyau et procédures conditionnelles
│   ├── skills/coding-session-statistics/SKILL.md
│   ├── systemd/cgpt-approval-bridge-controller.service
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
│       ├── cgpt-approval-bridge-opencode-sse-client.mjs
│       └── cgpt-approval-bridge-opencode-client.mjs
├── plugins/cabu/                     # plugin Codex d'entrée CABU
│   ├── .codex-plugin/plugin.json
│   └── skills/cabu/SKILL.md
├── src/                 # bridge Python
├── .codex/
│   └── commands/        # commandes /CAB et /CABU
├── PROJECT.md
├── TECHNICAL.md
├── BUILD.md
├── README.md
└── CHANGELOG.md
```

Les caches d'installation Codex ne font pas partie des sources du projet.

## 4. Prérequis d'exécution

### 4.1 Broker

- Python 3 ;
- système Unix compatible avec le verrouillage utilisé par CAB ;
- accès en lecture/écriture à l'espace persistant CAB ;
- OpenCode capable de lancer un serveur MCP local `stdio`.

Le broker n'utilise actuellement aucune dépendance Python tierce.

### 4.2 Plugin, contrôleur et superviseur

- Node.js avec les API Web utilisées par les scripts ;
- commande `codex` permettant `codex app-server` ;
- accès local à OpenCode ;
- possibilité d'exécuter le contrôleur hors sandbox.

### 4.3 Statistiques de session

Installer le jeu source complet CAB 1.10.6, notamment resource-coordination.mjs, statistics.mjs, observation-statistics.mjs, statistics-maintenance.mjs et import-observations.mjs avec leurs noms cgpt-approval-bridge-*. Le registre utilise le schéma 4 ; les schémas 1/2/3 restent lisibles en mode migration requise. Les snapshots statistiques cumulatifs lisent 1/2 et les observations ont leur stockage privé distinct schéma 2 lié au projet (les bundles importés restent schéma 1). Le magasin broker extensible 2 et le transport MCP sont conservés ; les capacités du nouveau protocole sont vérifiées avant permission.

Une conversion de runtime exige maintenance explicitement autorisée, quiescence, sauvegarde privée et qualification du jeu complet. Les RUN, jobs, candidates, demandes consommées et reçus sont conservés. Les RUN restent en pause ; le transport est vérifié en lecture, puis le prévol d’un seul RUN est autorisé après levée explicite du gel, en maintenant les pairs suspendus. Le métier reste interdit jusqu’à once, exit 0 et libération prouvés. Avant nouvel usage, /coordination/rollback et la sauvegarde permettent le retour exact ; après de nouveaux effets, une réconciliation/conversion est requise. Les anciennes acquisitions globales ordinaires sont refusées dans le nouveau profil. Une préparation source n'installe rien, ne propage aucun prompt et ne migre aucun RUN actif.

L'importeur est distribué sans dépendance tierce. Il transforme uniquement les fichiers d'audit explicitement désignés, en lecture progressive et filtrée, puis produit un jeu privé. Il ne suit aucun chemin issu du contenu et ne démarre aucun collecteur. Les consultations courant/dernier/24 h/7 j/30 j restent ponctuelles et neutres.

Le skill `coding-session-statistics` est embarqué dans le plugin CAB avec
ses métadonnées. Il utilise l'historique persistant et l'outil natif Codex
`mcp__codex_app__get_usage_limits` pour le quota hebdomadaire. Il ne nécessite
ni plugin Tools Codex ni skill `cgpt`. Une source indisponible produit `N/A`
motivé ; aucune donnée de session ou de quota n'est embarquée dans le paquet.
Les rapports sont produits dans les archives du projet piloté, jamais dans
le cache du plugin.

### 4.4 Supervision système

Le healthcheck 1.0.0 observe le contrôleur et le superviseur sans les redémarrer.
Les actions de cycle de vie restent pilotées après réconciliation. Une distribution sans systemd utilisateur devra fournir un
mécanisme équivalent ou adapter ces composants.

## 5. Installation du broker dans OpenCode

OpenCode doit déclarer CAB comme serveur MCP local `stdio`.
En OpenCode V2, la déclaration est un membre de `mcp.servers` nommé
`cgpt-validation`, avec `type: "local"` et le point d'entrée du broker dans
`command`. La forme V1 qui place directement le nom sous `mcp` n'est pas prise
en charge. Ne pas copier de secret dans la configuration du projet.

Le point d'entrée source est :

```text
src/cgpt_approval_bridge_server.py
```

Les trois modules Python CAB doivent être installés dans un même emplacement importable :

```text
cgpt_approval_bridge_server.py
cgpt_approval_bridge_router.py
cgpt_approval_bridge_journal.py
```

Le broker doit disposer d'un espace persistant en écriture pour son magasin, son journal, ses verrous, son checkpoint et l'état du circuit breaker.

## 6. Installation du plugin Codex

Le paquet installe `PROMPT` dans la marketplace CAB et déploie la commande
source `/PROMPT` lors de l’intégration des comptes Codex déclarés. Dans une
session fraîche au projet cible, utiliser `$prompt LIST` pour consulter le
catalogue. Le prévol CLI `cab prompt RDB --project-root RACINE` retourne la
révision du diagnostic en lecture seule. La commande source délègue au skill.


La source de la marketplace et du plugin se trouve à la racine du dépôt :

```text
.agents/plugins/marketplace.json
plugins/cab-approval-bridge/
```

Le plugin publié se trouve sous :

```text
plugins/cab-approval-bridge/
.codex-plugin/plugin.json
skills/approval-bridge/SKILL.md
skills/coding-session-statistics/SKILL.md
skills/coding-session-statistics/agents/openai.yaml
scripts/cgpt-approval-bridge-controller.mjs
scripts/cgpt-approval-bridge-reset.py
scripts/cgpt-approval-bridge-healthcheck.mjs
scripts/cgpt-approval-bridge-opencode-sse-client.mjs
```

Le catalogue `.agents/plugins/marketplace.json` référence ce plugin.

Le plugin embarque aussi la référence `skills/approval-bridge/references/session-reset.md`
et l'outil Python de purge, sans dépendance tierce. `/CAB start` les résout
depuis le plugin installé avant toute nouvelle session. Ils ne doivent pas
être copiés depuis un ancien cache divergent. L'outil reste dans le paquet ;
ses cibles sont seulement les espaces runtime CAB résolus, jamais le paquet
ou les sources du projet piloté.

Le plugin distribue aussi un modèle d'unité systemd utilisateur. Son
installation effective est différée au premier `/CAB start` : la commande
copie les ressources dans le profil Codex, écrit la configuration non secrète
du workspace, recharge systemd puis démarre explicitement le service. Elle ne
doit jamais appeler `systemctl --user enable`. `/CAB stop` arrête le service
mais conserve son unité inactive pour un démarrage ultérieur.

Les seules commandes distribuées sont `/CAB` et `/CABU` : `CAB.md` porte la
procédure canonique et `CABU.md` fournit l’entrée de mise à jour sans argument.
Le fichier `cab.md` et la commande `/cab` sont retirés. Les deux commandes ont
le même frontmatter de version. `/CABU` délègue à `/CAB update`, qui mène le
déploiement jusqu'au rapport terminal. Les commandes du profil sont remplacées
atomiquement depuis une source validée ; le retrait de l’ancienne entrée est
sauvegardé et annulé si la publication du jeu canonique échoue.

Les commandes Codex sont maintenues séparément dans :

```text
.codex/commands/CAB.md
```

Cet artefact orchestre `start`, `run`, `test`, `update` et `stop` pour les ressources CAB. Il
doit être distribué et installé avec son plugin et sa skill, sans prendre en
charge la décision métier ni le cycle de vie direct du broker MCP OpenCode.

La source de publication est `AzenorPixs/cab-codex-plugins`, branche `main`,
avec extraction sparse `.agents/plugins` et `plugins`. `/CAB update` compare
la version de base distante à la version du paquet source CAB. Si GitHub est au
moins à jour, il conserve la marketplace Git, actualise son instantané et
installe le plugin seulement si la version distante est plus récente. Si le
développeur demande l'installation d'une version source locale plus récente,
la commande utilise le mécanisme pris en charge `codex plugin marketplace add`
avec la racine CAB, installe le plugin local par `codex plugin add`, et garde
cette marketplace locale jusqu'à publication d'une version distante au moins
égale. Une mise à jour locale ne modifie pas les fichiers de cache du plugin à
la main.

Les commandes CAB du profil sont rapprochées de la source retenue (GitHub ou
locale) et remplacées atomiquement depuis un staging privé si cette source est
plus récente. Une copie locale plus récente ou divergente est préservée et
rapportée. Après validation du jeu complet, `/CAB update` arrête les trois
unités systemd CAB, met à jour les quatre briques, recharge systemd puis
redémarre les unités. Il ne lit pas les états RUN ou coordination en
précondition. L'API OpenCode reconnecte le broker si elle répond ; sinon ses
fichiers sont installés et le runtime broker est `INDISPONIBLE`. Aucune donnée
de projet piloté n'est modifiée.
La vérification d'intégration de la release doit confirmer que `/CAB start`
purge complètement l'ancien runtime avant une nouvelle session, observe
l'état réel `GET /api/mcp`, que le broker reste géré par OpenCode et que `/CAB test`
utilise la nouvelle session maîtresse. Une reprise ordinaire doit préserver
ses preuves sans purge ; sa session est conservée, sauf remplacement explicite
vérifié par `/job/recover`. Un prévol divergent conserve sa candidate et le
runtime. L'intégration du correctif doit vérifier le gel du superviseur, retry
explicite après refus sans effet, les identifiants neufs et la frontière native
conservée. complete exige toujours le prévol exact sans rejouer les écritures
validées. Un timeout seul conserve le polling de la même approbation ; effets
inconnus et preuves absentes suspendent la reprise. L'outil de purge et ses
gardes restent inchangés et réservés aux nouveaux RUN. Les tests locaux
utilisent des services simulés ; déploiement et contrôles d'une installation
réelle restent distincts.

La qualification source 1.0.2 doit couvrir les refus REJECTED obtenus par
poll_approval et get_approval après timeout, ainsi que les refus des preuves
divergentes, incomplètes ou accompagnées d'effets. La décision locale rejected
non consommée reste obligatoire ; les versions installées et les RUN gelés ne
sont pas migrés par ces tests. Les huit ancien protocole local et le skill
source doivent porter la même règle sans écraser leurs clauses spécifiques.

Le dépôt source reste l'autorité. Un répertoire de cache ou d'installation Codex ne doit jamais devenir la source de développement.

La sous-commande `/CAB status` est distribuée dans le même fichier de commande
Codex ; elle utilise les outils de lecture disponibles et les vues GET
existantes. Elle n’ajoute ni script, ni dépendance, ni migration runtime.
La préparation 1.10.6 reste une modification source ; l’installation dans un
profil et la mise en service des composants sont des opérations distinctes.

## Rattrapage de la consultation Codex

Après la migration de la base initialisée, la configuration du paquet Debian
réconcilie les projets Web prêts dont la provenance et les associations sont
vérifiées. Le traitement peut être relancé et conserve les révocations. Les
traces des associations et des révocations restent conservées en base.
La résolution des prompts du catalogue et la lecture MCP des métadonnées
disposent d’une voie indépendante de ce rattrapage. Elle s’appuie sur le
contexte natif vérifié du chat à la racine canonique d’un projet `READY`,
y compris après mise à jour d’une installation existante.

## 7. Versionnement

CAB utilise une version de projet explicite et cohérente entre ses artefacts.
Les tags de livraison sont égaux à la version, sans préfixe `v`. Les versions
historiques préfixées restent lisibles. La construction vérifie l’alignement
des métadonnées des sources, des clients et des plugins distribués.

La politique de projet indique le nombre de composantes. Une politique de
numéro supérieur est ordonnée après toute politique de numéro inférieur.
À politique égale, CAB compare les composantes de gauche à droite.
Consulter le change OpenSpec pour l’adaptation des tags locaux et les contrôles
de la livraison. Le `CHANGELOG.md` décrit les changements significatifs.

## 8. Publication du plugin

CAB distribue une marketplace Codex dans `.agents/plugins/marketplace.json`.
Pour une marketplace GitHub privée, ce fichier et `plugins/` doivent être
publiés à la racine d'un dépôt GitHub privé. L'administrateur de l'espace de
travail importe ensuite ce dépôt et le synchronise ; le compte GitHub connecté
doit disposer d'un accès en lecture au dépôt.

## 9. Forge et distribution Git

Le dépôt Git CAB constitue la source de vérité de développement.

Il peut être publié sur une forge distante principale et, si le mécanisme de distribution Codex l'exige, être synchronisé vers une forge compatible avec la publication du plugin.

Les artefacts générés, caches, états runtime et secrets ne doivent pas être versionnés.

## 10. Construction reproductible

Une release doit pouvoir être reconstruite uniquement à partir :

- du commit Git correspondant ;
- de la version déclarée ;
- des dépendances documentées ;
- des outils de packaging explicitement retenus.

En CICDF, la construction démarre depuis le commit attesté après la fusion
locale du candidat et le Nettoyage vérifié de son worktree de publication.

Aucune donnée runtime provenant de `.opencode/state`, d'un cache Codex ou d'une session OpenCode ne doit entrer dans l'artefact distribué.

## 11. Contrôles avant release

Le correctif source 1.0.1 ajoute le contrôle des règles natives des jobs armés.
Vérifier les refus sous `allow`, sous règles absentes ou indisponibles, les
dérives entre admission/décision/transmission et l'isolation entre RUN. La
réactivation distribuée suit `noReply`, PATCH `ask` vérifié puis génération
sans champ `tools`. Les tests HTTP simulés restent distincts d'une intégration
OpenCode réelle. Le jeu complet installé et les RUN actifs ne sont pas modifiés
par la préparation source ; sa mise en service exige une coordination séparée.

Avant publication :

1. vérifier la syntaxe Python ;
2. vérifier la syntaxe JavaScript ;
3. valider `.codex-plugin/plugin.json` ;
4. exécuter les tests CAB applicables ;
5. vérifier `/CAB start` et `/CAB test` dans un environnement d'intégration,
   avec une session persistante et un MCP `cgpt-validation` connecté ;
6. vérifier qu’une décision `approved` ne transmet qu’un mandat unitaire à une
   seule permission native corrélée, et qu’un second mandat reste en attente
   d’une nouvelle décision Codex ;
7. vérifier l'absence de secret ;
8. vérifier que les caches et états runtime sont absents ;
9. vérifier la cohérence des versions ;
10. mettre à jour `README.md` si nécessaire et valider l’Action Changelog
    en ouverture de l’étape 11 Publication. CAB indexe le journal avant envoi.

## 12. Packaging système futur

Un paquet Debian pourra être envisagé pour installer le broker, les scripts du contrôleur, les unités utilisateur nécessaires et la documentation.

Ce mode n'est pas encore spécifié et ne doit pas être implémenté implicitement.

## 13. Conteneurisation future

Une conteneurisation éventuelle devra respecter l'architecture CAB, notamment :

- MCP `stdio` entre OpenCode et le broker ;
- persistance explicite des états ;
- interfaces du contrôleur limitées au local ;
- accès nécessaire au Codex App Server ;
- séparation entre environnement OpenCode et contrôleur hors sandbox.

Le projet actuel ne définit aucune image Docker CAB.

## Distribution concurrente 1.10.6

Installer le jeu complet des scripts du plugin dans un même répertoire : le
contrôleur et le superviseur importent les modules job-context, supervisor-context
et runs, ainsi que resource-coordination, statistics, observation-statistics
et statistics-maintenance ;
l'importeur import-observations est également distribué. Le registre lance
registry-lock.py avec Python 3. Ces fichiers sont
indissociables et doivent partager la version source courante 2.3.2. Aucune dépendance tierce
n'est ajoutée. Les unités utilisateur existantes restent les points d'entrée.

Le retour historique à 0.87.2 exigeait libération ou gel réconcilié de tous les
RUN car son contrôleur ne comprenait pas le registre concurrent. Ce cas de
compatibilité historique ne définit plus `/CAB update` 2.1.6, qui remplace le
jeu versionné et redémarre les trois unités sans consulter les états CAB.

Le script cgpt-approval-bridge-prompts.py permet une revue sans écriture puis
une application explicite aux projets passés par --project. Il ne touche que
les neuf prompts pilotés et leur protocole ; les prompts directs sont contrôlés
par empreinte. Les sources PROMPTS restent non versionnées dans leurs projets.


## Distribution de CAB Monitor 1.10.6

Le moniteur est une brique indépendante, distribuée sans dépendance tierce :

- `scripts/cgpt-approval-bridge-monitor.mjs` ;
- `scripts/cgpt-approval-bridge-monitor-data.mjs` ;
- `scripts/cgpt-approval-bridge-monitor-management.mjs` ;
- `scripts/cgpt-approval-bridge-monitor-events.mjs` ;
- `scripts/cgpt-approval-bridge-run-steps.mjs` ;
- `scripts/cgpt-approval-bridge-statistics-maintenance.mjs` et
  `scripts/cgpt-approval-bridge-observation-statistics.mjs` ;
- `web-monitor/index.html`, `web-monitor/app.mjs`, `web-monitor/stats.mjs`,
  `web-monitor/style.css` ;
- `systemd/cgpt-approval-bridge-monitor.service`.

Le contrôleur importe également `monitor-events.mjs` et `monitor-management.mjs` ; le contexte de job et
le moniteur utilisent le catalogue `run-steps.mjs`. Ces modules doivent être
présents avec leurs noms complets à côté des scripts lors d’un déploiement
autorisé. La référence `skills/approval-bridge/references/run-lifecycle.md`
est distribuée avec le protocole, sans nouvelle dépendance. Les modules,
briques existantes, manifeste, unités, commande et supports annoncent 1.10.6.
Les ressources HTML/CSS sont rattachées à cette release sans format de version
artificiel. Les schémas et le protocole MCP sont conservés.

Le modèle systemd et la référence
`skills/approval-bridge/references/monitor-service.md` sont livrés sans effet
sur les profils actifs. Leur installation et démarrage sont différés à
un démarrage ou une reprise de pilotage autorisés, y compris /CAB start. Dès
résolution du workspace, avant PLLM et les contrôles OpenCode/modèle/MCP,
la procédure prépare le jeu indépendant, recharge systemd et démarre le moniteur,
sans activation au login. Une instance active conforme est conservée sans
modification. Ce contrôle reste obligatoire avec services CAB réutilisés.
Le lancement direct de README.md reste possible.

L'unité attend `~/.config/cab-approval-bridge/monitor.env`, non secret et privé,
et l'arborescence `~/.local/share/cab-approval-bridge-monitor/` avec scripts/
et web-monitor/ frères. Installer ensemble monitor, monitor-data, monitor-management,
monitor-events, run-steps, statistics-maintenance et observation-statistics
avec leurs noms complets cgpt-approval-bridge-*. Les ressources index.html,
app.mjs, stats.mjs et style.css sont requises. La fermeture de ces imports et
ressources est qualifiée par lancement d'un paquet isolé.

Le modèle ne déclare aucune dépendance au contrôleur ou au superviseur.
/CAB stop et le reset préservent son service, sa configuration et son jeu
installé. /CAB update 1.10.6 peut redémarrer explicitement le moniteur pendant
sa transaction de maintenance lorsqu'il était déjà actif, sans démarrer une
instance initialement inactive.
Un port ou workspace divergent est signalé, sans tuer de processus ni modifier
un service actif. Cette préparation source ne déploie rien sur le profil réel.

Le jeu 1.10.6 conserve STATS et la maintenance des historiques introduits en 1.6.0. Le module
statistics-maintenance et son import observation-statistics sont requis avec
le contrôleur et le moniteur, même pour une installation séparée du moniteur.
Les schémas JSON restent inchangés ; aucun remplacement de magasin, migration,
purge réelle ou redémarrage de service n'est exécuté par la préparation source.
La qualification navigateur couvre navigation, filtres, annulation, purge sur
fixtures et protection des contextes actifs dans Chromium et Firefox headless.

Le jeu 1.10.6 ajoute monitor-management.mjs aux imports du contrôleur et du
moniteur, avec son nom complet cgpt-approval-bridge-monitor-management.mjs.
Le catalogue privé est créé seulement lors du premier rangement autorisé ;
il reste séparé des sources et du runtime CAB. Les droits utilisateur
existants sur les unités dédiées suffisent aux commandes ; aucune élévation,
activation au login ou nouvelle dépendance n'est installée. Un Web lancé
manuellement conserve sa supervision, avec redémarrage systemd indisponible.
Les tests de commandes utilisent un adaptateur simulé, jamais les services
réels. Le jeu installé isolé doit contenir onze ressources, dont ce module.

## Distribution de la mise à jour active 2.1.6

Le plugin ajoute scripts/cgpt-approval-bridge-update.mjs, sa référence
skills/approval-bridge/references/component-update.md et broker/ contenant
cgpt_approval_bridge_server.py, cgpt_approval_bridge_router.py et
cgpt_approval_bridge_journal.py. src/ reste l'autorité ; les trois copies
distribuées sont contrôlées octet pour octet par le test de distribution.
Le paquet complet permet de mettre à jour le broker sans extraire du code
d'un autre commit ou réécrire la configuration OpenCode.

Le script est exécuté depuis le plugin installé, hors des destinations qu'il
remplace. Il valide et sauvegarde le jeu complet avant tout effet. Il ne modifie
ni cache de plugin, secret, environnement, drop-in ni projet piloté. L'invocation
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

### Correctif source de notification orpheline

`fix-orphaned-validation-admission` modifie seulement controller, job-context,
runs et resource-coordination, leurs contrats et tests. La base reste 1.10.6 ;
ce lot n'est pas une publication ou une installation. Le chargement doit être
prouvé par empreintes du jeu effectivement déployé et par la capacité publique
`notificationReconciliation: rejection-only-v1`, jamais par la seule version.
Les nouveaux reçus et le verrou rejectionOnly du registre 4 rendent un retour
aux anciens lecteurs stricts non garanti après utilisation. Aucun fichier
runtime antérieur ne doit être restauré pour effacer ces nouveaux reçus.

L'activation du correctif exigeait un mandat distinct. La procédure ordinaire
`/CAB update` 2.1.6 redémarre les unités sans consulter une récupération
ouverte ; le profil explicite frozen-recovery-controller conserve son autorité
BOOTSTRAP_HELD qualifiée, suivie d'adoption et du vrai HELD, sans installation
implicite par la préparation SCM. Le paquet distribue
maintenance-proof avec la fermeture d'imports du contrôleur. Les sources sont
1.10.6 ; broker, superviseur et Web 1.7.1 peuvent être conservés uniquement dans
la transition bornée qualifiée et explicitement annoncée. Leur mise à niveau
globale et toute reconnexion MCP restent hors de cette préparation.

Le paquet inclut aussi approval-metadata pour la projection filtrée d'une
observation native existante. Le mode managed-release doit être explicitement
sélectionné et qualifié pour l'installation visée : le profil gelé ajoute une
release du contrôleur et bascule sa seule entrée ; l'alignement ordinaire
prépare les quatre briques et leurs pointeurs. Aucun ancien fichier de release
n'est réécrit. Une installation liée ne doit pas être transformée en installation
plate ou réparée par une écriture à travers un lien.

### Distribution du complément 1.10.6

Le paquet distribue broker-artifact-proof.mjs avec update.mjs. La politique
reuse-readonly conserve les trois sources broker existantes et ne les traite
pas comme des destinations. La preuve JSON privée est fournie explicitement ;
ni propriétaire différent ni absence de droit d'écriture ne sont masqués.
Le banc tests/helpers/run-readonly-broker-two-uid.py utilise le conteneur
DEVOPS, des entrées hôte montées en lecture seule et deux UID réels dans son
espace éphémère. Comptes, droits et services hôte ne changent pas. Ce banc
ne constitue aucune activation du projet consommateur. Les archives L1/L2
restent les preuves historiques de leur version source 1.8.0.

## Distribution 1.10.6 — tests conteneurisés et rafraîchissement

La préparation conserve les modules existants et ajoute model-policy à la fermeture d'imports du contrôleur et du superviseur. Les réservations Docker/LXC sont intégrées à resource-coordination, runs et controller ; les ressources app.mjs, index.html et style.css portent le sélecteur de cadence et la disponibilité Web. Les copies broker restent identiques aux trois sources Python. Aucun paquet tiers ni nouveau service n'est requis.

Un registre 4 sans `testReservations` conserve ses clés logiques historiques, y compris Docker/LXC/navigateur, sans réécriture. Les nouvelles réservations de test exigent les identités canoniques et une permission native exige une réservation détenue ; une ancienne clé ne les autorise pas. Après premier usage de cette collection, un ancien lecteur strict refuse le format enrichi ; un repli exige alors une réconciliation/conversion autorisée, sans restauration d'une sauvegarde effaçant les effets récents. Cette préparation ne déploie rien et ne migre aucun RUN. La qualification utilise les fixtures de registre/HTTP et Chromium/Firefox headless ; elle n'atteste pas la restitution d'un environnement LXC réel ni une activation consommateur.

Les navigateurs externes de test déclarés dans DEVOPS.md, actuellement Chromium et Firefox, suivent aussi ce cycle avec les clés `browser:<hôte>/<navigateur>`. La réservation reste détenue jusqu'à fermeture des sessions WebDriver/BiDi et processus, libération des ports et profils temporaires du change, nettoyage puis vérification distincts. Les sessions utilisateur préexistantes sont préservées. Les ensembles navigateur/conteneur sont acquis atomiquement ; des mécanismes indépendants peuvent avancer.

## Distribution de la politique de modèle — 1.10.6

Distribuer cgpt-approval-bridge-model-policy.mjs avec controller, job-context et supervisor-context. L'updater exige ce module et contrôle sa version et ses imports. Installer aussi skills/approval-bridge/references/model-policy.md. Aucun paquet tiers n'est ajouté. Le chemin public OC_Codex_PLLM_CATALOG (alias OC_CGPT_PLLM_CATALOG) doit être configuré lors d'une installation autorisée ; l'updater conserve les environnements existants et cette préparation ne les modifie pas. Le nouveau protocole négocie pllm-auto-v1 pour les nouveaux jobs ; les anciens contrats et jobs restent lisibles.

## Qualification et installation locale — 1.10.6

Le jeu conserve ses modules et formats, avec le correctif de lecture bornée du registre. Le banc deux UID dispose de --large-registry pour qualifier un snapshot HTTP dépassant 2 Mio et un fichier privé dépassant 4 Mio, sans dépasser 16 Mio. Les installations locales explicitement demandées doivent préserver caches et anciennes releases, documenter la provenance et distinguer la version locale de la publication distante. Les sauvegardes et journaux de l'updater restent l'autorité de récupération ; aucun état métier n'est restauré.

La réparation ciblée du lecteur après échec de restauration est décrite dans `plugins/cab-approval-bridge/skills/approval-bridge/references/component-update.md`. Elle garde le journal et les stages initiaux, le même HELD et des releases immuables. Elle ne restaure aucune donnée métier ni ancien processus broker.

Pour un broker externe reuse-readonly, la qualification couvre aussi un enfant créé depuis un thread secondaire OpenCode. Le module de preuve est distribué avec le jeu complet ; UID, parent, commande, identité et unicité restent obligatoires avant libération de maintenance.

## Correctif 1.10.6 et installation locale

Les quatre briques, modules, plugin et commande sont alignés en 1.10.6. Le correctif providerMaxBytes reste dans le contrôleur ; aucun fichier d'environnement ou fournisseur n'est modifié. La maintenance qualifiée admet un broker encore chargé en 1.10.1 avec artefacts cibles 1.10.6 identiques au paquet, conserve le processus OpenCode, jobs et pauses, puis vérifie les quatre versions réellement chargées. Les anciennes releases et archives sont préservées.

## Livraison source du raccord 1.10.6

Distribuer prepare-model-policy.mjs avec model-policy, controller et le jeu complet. Le CLI prépare uniquement un patch non secret ; l'application au service appartient au démarrage ou à la maintenance autorisés après publication. Le jeu courant conserve toutes les copies broker identiques et les origines chargées précédemment admises, dont 1.10.2 et 1.10.3, dans le garde reuse-readonly. La préparation historique du raccord est documentée dans son archive ; aucune installation réelle n'est effectuée pendant la préparation SCM.

## Préparation du Monitor — 1.10.6

Les quatre briques, leurs modules, copies broker, manifeste avec cachebuster neuf, unités et commande partagent 1.10.6. Le HTML de repli annonce aussi cette version. Aucun format persistant ni transport métier ne change.

Le protocole commun est corrigé dans le référentiel template puis synchronisé vers la copie CAB. Les empreintes prouvent leur identité ; les autres projets consommateurs restent inchangés. Commande et skill reprennent ses règles PLLM de fraîcheur initiale et de conservation du choix, sans réessai automatique implicite.

La transition isolée historique de 1.10.3 vers 1.10.4 est qualifiée avec deux UID réels, succès et réponse de déconnexion perdue, grand registre, sources broker non modifiées par l'acteur de maintenance, OpenCode et PAUSE conservés. Les preuves sont sous output/scm/fix-monitor-manual-view-and-task-order. Elles ne constituent aucune installation ou activation du profil utilisateur.

## Commandes et incrément 1.10.6

Le jeu complet conserve les formats et gardes 1.10.4. Les trois commandes
partagent 1.10.6 ; le manifeste reçoit un cachebuster neuf. Les marqueurs de
blocs des prompts consommateurs restent stables pour éviter une duplication
lors d'une synchronisation autorisée. Aucun prompt consommateur n'est modifié.
Les preuves historiques 1.10.3 vers 1.10.4 restent attachées à leur version ;
la transition 1.10.4 vers 1.10.6 est qualifiée séparément en environnement isolé :
succès et perte de réponse à la déconnexion, deux UID réels, grand registre et
broker enfant d’un thread secondaire. Les preuves sont dans
`output/scm/add-cab-uppercase-update-alias/two-uid-tests-retry.log` ; elles ne
prouvent aucune installation du profil réel.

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

### Migration des identifiants en 2.1.6

La marketplace expose CAB et CABU ; le skill principal est nommé CAB dans
son frontmatter. Installer `CAB@cab_codex_plugins` et
`CABU@cab_codex_plugins`, puis vérifier identités et version commune avant la
maintenance. Sauvegarder le paquet de l'ancienne identité cab-approval-bridge
dans l'espace privé de l'updater avant son retrait géré. Le gestionnaire peut
supprimer l'ancien cache ; les sources, sauvegardes et ressources runtime
restent conservées. Les chemins et commandes compatibles sont détaillés dans
README.md, section « Identifiants publics CAB 2.1.6 ».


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

### Distribution de la continuité OpenCode

Le module `cgpt-approval-bridge-process-lifecycle.mjs` est inclus dans les scripts communs et dans la fermeture d’import du moniteur installé dans son répertoire dédié. Les services conservent leur processus lors d'un redémarrage OpenCode et attendent la vérification de la nouvelle instance. L’updater contrôle les syntaxes, versions et empreintes. Les trois unités gardent `RestartPreventExitStatus=78` pour un arrêt explicite incomplet ; aucune activation au login ni nouvelle dépendance n’est ajoutée.

Le banc de processus exige une terminaison sous cinq secondes, libération des verrous et conservation des RUN, jobs armés et gels synthétiques. Les scénarios de maintenance hérités sont réexécutés avec la cible source 2.1.6 ; les preuves antérieures 2.1.5 restent historiques. La préparation source et ses tests ne provisionnent, n’installent et n’activent aucun composant réel.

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

Le skill et la commande distribuent la procédure [coding-incidents.md](plugins/cab-approval-bridge/skills/approval-bridge/references/coding-incidents.md) : signalement au chat « Correctif CAB - OC », réutilisation ou création conditionnelle et suivi jusqu’au correctif puis à son activation CABU vérifiée. Les propriétaires des sessions conservent leurs mandats et preuves ; la livraison source et l’activation restent distinctes.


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

postinst exécute `cab finalize` : reçu et intégrations des comptes configurés sont
actualisés sans invoquer cab update. L’empreinte des contenus et les marqueurs
par compte évitent les doublons, y compris depuis un ancien wrapper CABU en mémoire.
Qualifier l’installation APT directe, les clients non root et la préservation des
sessions avant activation ; sauvegarder la base avant les migrations de suivi.

La migration0011 ajoute l’instantané projet et sa table publique de projection.
L’installateur ajoute cette table à la publication Electric sous administration
PostgreSQL locale, après migration. Un retour à0010 exige d’abord le retrait de
project_metadata_projection de la publication, puis la migration inverse ;
seul l’instantané régénérable est perdu. Qualifier mise à niveau, installation
neuve et droits de lecture séparément avant activation.

La mise à jour CAB peut être demandée par le MCP cab_update ou par le bouton
permanent de /administration/update. CAB conduit seul le job durable via
cab-update.service, hors du groupe du service actualisé, et retourne OK avec
la version uniquement après vérifications Debian, READY et finalisation.
Tout client CAB actif authentifié est admis pour cette seule opération officielle,
sans liste de comptes, commande arbitraire ou sudo client. Les reçus inconnus
restent protégés et ne provoquent aucune réinstallation automatique.

prepare.py refuse toute divergence de version Python, frontend, manifestes ou
commandes avant mutation des payloads. La migration0012 ajoute les jobs et le
cache de disponibilité. L’unité cab-update.service est livrée sans dépendance
à cab.service, pour survivre à son redémarrage. L’activation initiale depuis
un ancien paquet sans outil MCP passe une fois par l’update administratif existant.
Les versions3.2.0 partiellement configurées ne sont pas des succès CABU.

La surveillance Git utilise inotify et le paquet `inotify-tools` déclaré au manifeste. Les délais sont initialisés dans PostgreSQL et modifiables à chaud dans Administration / Git.

## Clôture Git 3.2.17

Les nouveaux RUN de change GIT ou CICD de CAB 4.0.0 conservent leur
worktree pendant Nettoyage, Publication et réconciliation. Pour la
livraison CICD, le reçu de construction identifie le commit utilisé
comme source immuable. Le nettoyage de l’atelier ne retire que les
fichiers d’essai, et la restitution du worktree attend le résultat
confirmé et l’absence de modifications propres à conserver.

La migration additive 0037 crée le journal terminal sans modifier les données
existantes. Elle utilise le rôle migrateur CAB ; le compte applicatif ne reçoit
pas de permission de création de schéma. Après les builds et publications Git,
CAB fige les statistiques et le BLOCKERS.md éventuel, puis publie le commit
terminal et déplace son tag de version sans v. La clôture attend les reçus.
Pour 3.2.17, les releases DIU restent différées sur choix explicite du développeur.

## Référentiels et modèles du paquet Debian

La configuration Debian applique le schéma avec `cab` avant de réconcilier la publication Electric. Une reprise conserve la migration déjà appliquée.

Le manifeste installe aussi `integrations/templates/` dans
`/usr/share/cab/templates/`. Le catalogue standard de Forgejo 16.0.2 est conservé
sous `integrations/templates/licences/`, un fichier Markdown par licence.
La migration `0092_license_catalogue` crée la table PostgreSQL `licence`.
La migration `0093_project_default_license` initialise la préférence
globale à WTFPL dans la ligne `project-default-license` de la table
`administration`. Sa réversion retire cette seule ligne.
Elle contient une projection reconstruisible du catalogue, avec la catégorie
et les champs du tableau. La migration additive et réversible
`0093_license_fingerprint_and_year_label` ajoute le SHA-256 des octets de chaque
Markdown et le libellé des dates partielles. L’API reconstruit les lignes
à la première synchronisation après migration et détecte les changements
de contenu même lorsque la taille et la date du fichier sont identiques. Le plan de
restauration TED couvre cette seule projection après alimentation.

Le paquet distribue les cinq squelettes BUILD.md, DEVELOPMENT_MAP.md,
PROJECT.md, README.md et TECHNICAL.md, ainsi que AGENTS.md, CODING_RULES.md
et .gitignore. CAB résout le lot Web vérifié lorsqu’il est disponible et
les fichiers distribués par le paquet dans les autres cas. Le service génère
DEVOPS.md dans le sous-répertoire `templates` de son état privé,
`/var/lib/cab` par défaut, et y conserve le calendrier de génération.
Il recalcule la projection à partir des octets du document généré.

La migration additive `0090_project_templates` crée la table PostgreSQL
`project_templates` pour le Markdown et les variables de publication de
CODING_RULES.md. En l’absence de ligne, CAB lit la personnalisation historique
ou le modèle livré. CAB conserve les personnalisations des autres modèles
éditables dans le même sous-répertoire privé.

La migration additive `0091_project_template_catalog` conserve le catalogue
dans `project_templates` et crée sa projection publique reconstruisible.
L’amorçage et la mise à niveau inscrivent cette seule projection dans Electric.
Le retour retire les objets dérivés sans supprimer les documents de référence
ni les personnalisations.

Le manifeste Debian installe `integrations/prompts/` et `integrations/mandats/`
sous `/usr/share/cab/`. Le service amorce les répertoires actifs sous
`/var/lib/cab/` et conserve leurs révisions lorsque le paquet est mis à jour.
La migration PostgreSQL du catalogue est additive.
La migration additive `0074_action_catalog_counts` ajoute deux compteurs à la
table `actions` et étend les droits de lecture Electric à ces colonnes. Le
traitement de fond initialise les valeurs des actions existantes au démarrage.
Le retour de migration retire les deux droits et colonnes dérivées.

La migration additive `0075_action_artifact` crée le registre
`action_installations`. Son retour retire les reçus de ce registre. La
qualification de mise à niveau vérifie la migration et l’ajout de PROMPT
aux installations qui disposent déjà d’un catalogue actif. La
réconciliation des mandats dédiés passe par les comptes déclarés. Les
composants système protégés continuent à être installés lors de la
finalisation du paquet.

La migration additive `0083_session_stage_progress` reprend le décompte par RUN à partir des passages et des événements historiques. Le retour retire les colonnes dérivées de `sessions` et de la projection Electric. Les passages et reçus historiques restent disponibles.
La reprise ajoute les épingles personnelles correspondant aux archives vérifiables incomplètes. Le retour ne supprime pas les épingles personnelles.

La migration de données `0086_credit_no_action_stages` recalcule les projections des RUN avec une dispense validée sur preuve native. Elle préserve les passages, reçus et épingles existants. Son retour recalcule les projections avec le décompte antérieur.

La migration de données `0087_reconcile_stage_dispensations` recalcule les deux projections de progression pour les RUN comportant une étape sans exécution ou un profil de revalidation. Son retour applique les règles de 4.12.3. Les passages, les événements, les clôtures et les épingles ne sont pas modifiés.

### Reprise après le commit de livraison

L’administrateur local utilise les actions `inspect_interrupted_postcommit` et `resume_interrupted_postcommit` de `session.delivery.policy`. L’admission requiert l’identifiant du RUN, le reçu de livraison, l’empreinte de l’aperçu, une justification et un identifiant de demande stable. Suivre ensuite le reçu de livraison d’origine. Un effet aval non écarté ou une divergence conserve la protection.

La migration additive `0089_session_lot_codes` ajoute `sessions.lot_codes` et `cab_core_sessionprojection.lot_code`. Electric lit la colonne de projection sur la publication existante. Le profil TED protège la restauration dès que les colonnes ajoutées contiennent des données.

Pour GIT sous NV, ces mêmes actions vérifient le reçu de commit sans tag,
les dispenses de version, l’empreinte de configuration et les empreintes des
tags sur les forges. La reprise est admissible à la frontière où les opérations
aval demeurent vierges. CAB conserve la référence de publication et relance
la continuation sur le même reçu. Le prévol de reprise est en lecture seule.

### Reprise après interruption du verrou de nettoyage

Le verrou du nettoyage de publication vise la ligne de livraison. Pour une
livraison versionnée interrompue au verrou avant le premier effet distant, la
reprise administrative peut relire le reçu d’origine. Elle vérifie le retrait
du worktree, la projection locale, l’événement d’interruption, les références
Git et les étapes encore indemnes. Les références distantes sont comparées
au plan d’origine. La continuation conserve le commit et le tag attestés.

### Reprise d’une release Debian GitHub incertaine

Pour un reçu dont la seule release indéterminée est la release Debian GitHub,
CAB peut observer le tag, l’inventaire authentifié des releases et le paquet
construit. L’admission impose la concordance des références, des étapes
acquises et de l’absence de la release. Le worker revérifie la même preuve
avant de poursuivre, protège un asset concurrent et conserve l’admission
sur le reçu d’origine.

### Reprise de la restauration TED après redémarrage

Avant la bascule Web, CAB conserve les fichiers cadrés du candidat dans le
stockage privé du RUN et lie la copie à l’intention de la génération. Si
l’atelier a disparu, la restauration relit les octets attestés et confirme
l’opération déjà émise auprès du contrôleur. Un candidat encore présent est
toujours vérifié sur l’atelier. L’absence de preuve et les divergences bloquent
la reprise. La copie et les points d’une génération précédente ne sont pas
écrasés.
