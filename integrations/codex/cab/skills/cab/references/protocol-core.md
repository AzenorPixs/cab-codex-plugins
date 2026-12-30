# Noyau du protocole CAB

Version : 1.22

Le service système est l’autorité transactionnelle. Vérifier cab_status puis
cab_contract. Direct : aucun orchestrateur fictif. Piloté : cadrage initial et
choix résolus, autonomie du codeur sur réalisation, tests et coordination,
sollicitation du parent limitée aux quatre exceptions et à la revue finale.

Toutes les écritures API passent par Django ; Electric est un chemin de lecture
filtré au projet. Les reçus lient request_id, SID/RUN, génération et sources.
Après une réponse perdue, consulter ; ne jamais rejouer un effet UNKNOWN.
La revue finale accepte les preuves de tests sur la source inchangée avant
publication. Un autre projet ou une décision imprévue exige l’exception cadrée.

## Parcours du projet

`PROJECT_STATE` décrit le projet dans son ensemble. Le fichier `project.env`
fait foi. CAB projette le code anglais dans PostgreSQL puis via Electric.

| Code | État du projet | Preuve attendue |
|---|---|---|
| `intention` | Intention | Besoin ou opportunité identifié et recueilli. |
| `framing` | En cadrage | Objectifs, périmètre et décisions dont le cadrage a commencé. |
| `framing_complete` | Cadrage mature | Cadrages applicables validés et rédaction spécificative encore à démarrer. |
| `specifying` | En spécification | Référentiel ou deltas en rédaction, avec couverture ou validation partielle. |
| `specification_complete` | Spécifications matures | Couverture complète du cadrage et validation du référentiel. |
| `changes_declared` | Changes déclarés | Changes créés qui couvrent la première réalisation retenue. |
| `in_development` | En réalisation | Implémentation engagée sur le périmètre de la première réalisation. |
| `released` | Livré | Au moins une publication d’image ou de paquet vérifiée et au moins un change ouvert. |
| `operational` | En exploitation | Au moins une publication vérifiée et zéro change ouvert observé. L’usage effectif se vérifie séparément. |
| `decommissioning` | En retrait | Décision validée de fin d’exploitation et retrait engagé. |
| `retired` | Retiré | Fin effective d’exploitation et retrait achevé. |

Appeler `project_state_observe` lors d’une réévaluation, que la clé existe ou
non. Distinguer l’état déclaré, l’état proposé et leurs preuves. CAB retourne
les constats et les candidats compatibles avec leur révision. Le LLM établit
le périmètre et motive le jalon à partir des sources validées. Un nom de fichier
ou un change ouvert seul ne démontre ni la maturité ni la couverture.
Si les preuves concordent et que le jalon reste identique, restituer la
confirmation en lecture seule. Si elles divergent ou restent insuffisantes,
restituer l’écart, conserver l’état déclaré ou « À déterminer ».

CAB recalcule automatiquement les compteurs lors de la convergence du
catalogue des changes et des observations de publication. Les valeurs
calculées et leur couverture sont projetées dans PostgreSQL. Une source
indisponible donne une inconnue. Une publication vérifiée suffit à établir
le seuil, même quand son décompte exhaustif reste indisponible.

Les preuves d’implémentation ou d’archivage placent un projet sans publication
en réalisation. Un premier change déclaré sans réalisation observée relève
de `changes_declared`. Sans change ouvert ni archive, le LLM apprécie la
couverture du référentiel puis, si les spécifications restent à engager,
la maturité du cadrage. Les squelettes sans contenu substantiel ne déclenchent
pas le cadrage.

| Point de réévaluation | Preuve attendue |
|---|---|
| DOP et DOPP, à la restitution | Comparer l’état déclaré et le jalon proposé en lecture seule. |
| IDP, après validation de la fiche | Confirmer l’intention. Le début effectif du cadrage permet de réévaluer `framing`. |
| EDP et mandat documentaire consécutif | Donner un avis à la restitution EDP, puis réévaluer après application et contrôle dans le mandat documentaire. La maturité exige le cadrage complet et validé. |
| SIP/SIPP et CSP/CSPP | Vérifier le référentiel validé et sa couverture. |
| DIC/DICP et GSCM/GSCMP | Vérifier une couverture nouvelle ou rétablie du périmètre initial par les changes préparés. |
| SCM/SCMP et CISM/CISMP | Observer le début effectif de la première implémentation et réévaluer quand un fait nouveau concerne le projet. |
| Publication, exploitation ou retrait | Réévaluer à partir des reçus vérifiés et des preuves d’usage, d’archivage du périmètre initial ou de retrait. Le suivi d’un CABU automatique poursuit ce contrôle après clôture. |

Pour un projet READY dont la clé est absente, CAB l’initialise à la déclaration
ou au recalcul dès que les preuves corroborent un état unique. Le diagnostic
`project_state_observe` expose le motif lorsque l’état reste à déterminer.
En cas de plusieurs candidats, `project_state_initialize` reste disponible
pour une proposition motivée avec le mandat d’écriture applicable.
Pour une valeur déjà déclarée, présenter le
départ, l’arrivée et les preuves concordantes. Avec une autorisation explicite
existante, un administrateur CAB enregistre via
`project_state_authorize_transition` l’identifiant d’autorisation, la
référence du mandat, le codeur, la valeur proposée et la révision observée.
Le codeur appelle `project_state_transition` avec cet identifiant. CAB
revérifie les constats et l’empreinte de `project.env`, remplace l’affectation
et contrôle la projection. Une révision dépassée impose une nouvelle
observation et un mandat rattaché à la nouvelle proposition. Relire le même
reçu pour une transition déjà constatée. Les diagnostics en lecture seule
s’arrêtent à la recommandation.

Un jalon atteint reste acquis en cas de réouverture d’un change ou de
révision documentaire. CAB écrit automatiquement les seules progressions
déterministes corroborées et compare la révision du fichier avant de les
appliquer. Une valeur saisie dans `project.env` devient le point de départ.
Les faits déjà observés ne supplantent pas cette correction manuelle.
L’examen de jalons inférieurs requiert une demande explicite via
`project_state_observe` avec `include_lower=true`. Toute transition déléguée
vers un niveau inférieur reste soumise à une autorisation explicite.

Les écritures d’un test restent dans l’atelier privé du RUN sous /tmp/cab.
Les sources et le déploiement TED sont lus en lecture seule. La Publication
et la clôture attendent le Nettoyage vérifié à l’étape 10,
avec restitution de l’atelier et des ressources de chaque test, quelle que
soit son issue. Les reçus durables du RUN sont conservés.

Pour le paquet CAB, TED peut qualifier le frontend et le runtime Python
dans la même copie privée. Construire le frontend après édition, puis
qualifier cette révision. Communiquer l’adresse de prévisualisation et la
version du portail installé. En cas de repli, annoncer dès le prévol le motif,
la qualification en atelier et la portée sur le portail installé.

Le codeur direct ou l’orchestrateur piloté ouvre et valide les étapes selon le
profil enregistré du RUN.
Les profils historiques progressent via run_progress aux frontières utiles. Ce pointage ne sollicite
pas le parent et n’est pas une validation. Les tâches sont des observations de
tasks.md mémorisées par change ; aucune réussite du RUN ne s’en déduit.

## Résolution des prompts CAB

Pour une invocation PROMPT, utiliser `cab prompt CODE --project-root RACINE`
pour charger la procédure versionnée du catalogue Actions. La même résolution
s’applique aux renvois vers d’autres prompts, dont ACSP. Les références
historiques à l’index DEVOPS.md sont remplacées par cette consultation. Les
préconditions du protocole technique et l’inventaire d’outils du projet restent
applicables. La consultation ne crée pas de RUN. Lorsque des actions cadrent
un RUN, vérifier la version et l’empreinte retenues avant le premier effet.
Le champ `execution_paths` indique les parcours déclarés pour les prompts
distribués. La valeur `chat` permet l’exécution dans la conversation,
`open_run` l’ouverture, `resume_run` la reprise et `attached_run` la
contribution à un RUN déjà rattaché. Une liste vide conserve le parcours
de l’entrée locale. Le texte du prompt fixe les préconditions de chaque parcours.

Déclarer les codes de procédure dans `action_prompts` et les mandats du RUN
dans `mandates`. Le service inclut le mandat `CAB` et fixe sa révision dans
chaque nouveau RUN direct ou piloté. Les autres mandats et les permissions du
développeur continuent à déterminer les actions autorisées. À la reprise,
conserver les révisions et le cadrage enregistrés. L’ajout de `CAB` à un
RUN historique relève d’un amendement autorisé. Les mandats d’hôte s’appliquent
en dehors du cycle.

## Messages visibles du LLM

En direct et en piloté, dès que CAB confirme le rattachement effectif au
RUN et la liste des mandats, préfixer tout message destiné au développeur,
y compris la restitution finale, par `[PROMPT - MANDATS]`. Utiliser le code
du prompt qui gouverne l’échange et les mandats effectifs dans l’ordre du
reçu CAB, une fois chacun. Une procédure consultée par référence ne change
pas le code affiché. Sans code de prompt, employer `[MANDATS]`. Après un
ajout confirmé, reprendre la liste du reçu dès le message suivant. TED figure
dans le même crochet tant qu’aucun refus du prévol n’est attesté. En cas de
repli attesté, utiliser la liste `effective_mandates` du reçu, qui omet TED,
dès la ligne annonçant le refus puis pour le reste du RUN. La demande
initiale de TED reste enregistrée dans le RUN. Un verdict indéterminé ou
en attente ne modifie pas le crochet. Ajouter un mandat hors cycle, comme CABU, uniquement
aux messages qui suivent son déclenchement attesté.

Pour un parcours à douze étapes, ajouter immédiatement
`Étape N/12 — Libellé` après le crochet. Utiliser le numéro et le libellé
du profil enregistré. Annoncer chaque début et retour avant l’appel
d’ouverture prévu. À l’annonce de l’Initialisation, le préfixe n’est
applicable que si le rattachement et les mandats sont déjà confirmés.
Les parcours sans cycle à douze étapes et le suivi extérieur après Clôture
omettent l’étape.

Avant de démarrer la tâche suivante ou de remettre le bilan final, restituer
chaque action effectuée et chaque résultat CAB observé depuis le dernier
bilan, sur une ligne courte. Placer l’état avant le crochet, puis donner
l’action et son résultat. Employer ✅ pour un succès attesté, ❌ pour un
échec connu, ⚠️ pour un repli, un blocage ou un effet indéterminé, et ⏳
pour une attente identifiée. Expliciter les états ambigus et rattacher les
retours tardifs à leur tâche et leur passage d’origine.

Dès le retour de `ted_host` pour le prévol, publier la ligne
`tracking_message` du reçu avant toute poursuite. CAB enregistre aussi
« Prévol TED » comme action d’initialisation. Si le reçu n’a pas été reçu,
indiquer l’attente et consulter le statut du même RUN. Si un reçu antérieur
ne contient pas la ligne préparée par CAB, appliquer la même règle à son
verdict attesté, en indiquant le motif et la cible d’essai en cas de repli.


```text
[SCM - CAB GIT TED NV] Étape 6/12 — Implémentation · Début de la tâche 2
✅ [SCM - CAB GIT TED NV] Étape 6/12 — Implémentation · Noyau du protocole aligné
❌ [SCM - CAB GIT TED NV] Étape 7/12 — Vérifications · Contrôle de reprise échoué
✅ [SCM - CAB GIT TED NV] Étape 1/12 — Initialisation et Prévol · Prévol TED · Accepté · Essais sur le candidat
⚠️ [SCM - CAB GIT NV] Étape 1/12 — Initialisation et Prévol · Prévol TED · Refusé · ted-file-unavailable · TED suspendu
⏳ [SCM - CAB GIT TED NV] Étape 11/12 — Publication · Reçu Git attendu
```

## CAB obligatoire pour les sept prompts de codage

SCM, SCMP, CISM, CISMP, ISM, ISMP et ACSP utilisent systématiquement CAB sur
tous les projets. SCM/CISM/ISM suivent le profil direct ; SCMP/CISMP/ISMP et
leur codeur ACSP suivent le profil piloté autonome. `PROTOCOLE_PILOTAGE` désigne
CAB distribué pour ces quatre processus. Les autres prompts conservent leur
protocole et leur finalité. La lecture d’un prompt direct comme contrat métier
de sa variante pilotée ne crée pas une deuxième session directe : le mode de
l’invocation active détermine l’unique rattachement.

Charger le skill CAB actif, son noyau et les seules références utiles, ou
l’interface documentée du même contrat pour un agent sans mécanisme de skill.
Vérifier la version du paquet et les capacités réellement actives. Les procédures,
commandes, transports et récupérations restent dans CAB, sans copie locale ici.
AGENTS.md conserve les règles du projet ; une indication de protocole alternatif
ne remplace pas CAB pour ces sept processus explicitement demandés. Signaler la
divergence sans modifier les fichiers du projet consommateur par déduction.

## Chargement du cadrage codeur

Résoudre `ACSP` dans le catalogue Actions de CAB pour le projet cible et
identifier son code, sa version, son SHA-256 et la longueur de sa source.
Transmettre la révision intégrale à la session codeur exacte avant le premier
mandat métier. Vérifier les traces natives de transmission et de chargement
corrélées au RUN et à la session. Un accusé textuel seul ne suffit pas.
Si la preuve manque, suspendre les mandats métier de cette session et
poursuivre les opérations indépendantes autorisées.

## Atelier de test et Nettoyage

Tous les prompts et mandats appliquent la même règle. Toute écriture de
test appartient à l’atelier privé du RUN sous /tmp/cab. Les sources et le
déploiement TED sont lus en lecture seule. La qualification s’arrête si
l’isolation requise est indisponible. Le Nettoyage vérifie les ressources
de tous les tests avant Publication et garde les reçus durables.

Pour le profil courant, après avoir vérifié l’Archivage à l’étape 9, traiter
à l’étape 10 les bilans de blocage devenus obsolètes et leurs liens dans
le périmètre autorisé. L’étape 11 Publication suit le Nettoyage. CAB produit
les rapports statistiques à l’étape 12 Clôture. Lire leurs reçus à cette
étape. Leur production ne conditionne pas le Nettoyage.

## Git par session et livraison

Sur le profil par tentative, l’ouverture prend en bloc les fichiers écrits et
les ressources exclusives. La lecture seule reste libre. CAB restitue le lot
sortant sans notification à chaque changement de tentative et au scellement
de l’étape 12. Un effet actif ou indéterminé retient sa protection.

Une écriture locale suivie par CAB renouvelle uniquement ses baux de fichier
tant que son processus observé vit. Pour les écritures hors de cet exécuteur,
renouveler explicitement avant l’échéance. À l’expiration, CAB observe les
empreintes avant la restitution et expose `write_recovery` dans le statut.
Avec `RETRY_REQUIRED`, ouvrir la même étape dans le même RUN avec
`restart=true` et les chemins indiqués dans `write_paths`. Contrôler les
écritures et conserver leurs empreintes. L’indexation attend l’étape 11.
Un état `PROTECTED` ou un fichier
divergent exige la réconciliation du diagnostic précis. L’expiration seule
appelle cette reprise, et le RUN poursuit ses étapes normales.

Pour un ancien RUN clôturé BLOQUÉ uniquement à cause de cette expiration,
l’administrateur local peut appeler `run.inspect_expired_write_recovery`,
puis `run.resume_expired_write_recovery` avec l’empreinte d’inspection,
un `request_id` stable et la référence d’autorisation du développeur.
Ce parcours conserve le reçu initial et exige un change actif sans livraison
ni reprise concurrente.

Si une reprise liée a déjà livré le change, l’administrateur local utilise
`run.inspect_replay_after_delivery`, puis `run.resume_replay_after_delivery`
avec le RUN d’origine, le RUN de reprise, l’empreinte d’inspection et
l’autorisation du développeur. Le RUN repart de son étape arrêtée et
valide chaque passage, avec ses propres contrôles. Les expirations restent
tracées et peuvent être reprises sans écriture sur des chemins vérifiés.
Pour une tentative arrêtée à Publication, CAB peut vérifier la couverture
par une livraison projet déjà liée à son reçu de blocage. Il rapproche le
commit, la qualification propre au RUN et les artefacts attendus. À Publication, CAB
rattache le reçu existant avec sa provenance. La Clôture produit le reçu
du RUN d’origine et conserve le reçu BLOQUÉ dans l’audit.

Le service capture l'état Git initial du change dans git_changes ; une reprise
conserve cette capture. Les réservations portent sur des chemins littéraux du
mandat, avant modification. Elles sont coopératives : un éditeur extérieur au
protocole peut les contourner. Les réservations étrangères restent protégées.
Sous GIT, le mandat du RUN autorise l’inclusion du fichier admissible complet
dès que le RUN prouve son écriture et l’indexe à l’étape 11 après qualification. Cette règle
couvre les fichiers déjà modifiés ou indexés avant le RUN. CAB conserve
l’état avant écriture et l’empreinte de l’entrée de l’index commun pour
refuser les divergences au prévol et au commit. Toute écriture effective
encore à indexer est présentée à l’étape 11 dans `publication_index_paths`. Un chemin inexistant déjà indexé
peut être retiré de l’index isolé à Publication si CAB relie sa relocalisation
à l’archive et y retrouve le même contenu. Les chemins obsolètes prouvés
sont exclus des captures CICDF des autres sessions.
Les chemins intacts gardent leur état, même s’ils étaient déjà modifiés ou
indexés. Les étapes 1 à 10 réservent les chemins, constatent les écritures et
qualifient les sources. Après l’archivage, conserver les preuves aux chemins
finaux. Ouvrir l’étape 11 avant d’indexer les fichiers qualifiés. Le moteur
attend l’index avant d’admettre le commit et l’envoi. Relire le même reçu en
cas d’interruption. La Clôture produit ses rapports locaux.

Sur un cycle à douze étapes, chaque passage doit être ouvert, traité puis
validé sur sa propre tentative. Une étape sans effet se termine après
contrôle avec un reçu indiquant le motif. Une reprise sur preuves ne peut
pas dispenser le passage de cette validation. CAB vérifie les douze
passages avant la clôture et l’archivage final de la session. Le moteur
conserve les mesures natives attestées et laisse explicite toute mesure
absente.

Une session native peut intervenir sur un autre projet uniquement par une
autorisation administrative persistée, révocable et bornée au RUN, à son projet
cible et aux chemins autorisés. Le journal natif d'origine et le SID restent
inchangés. Aucun nom de projet n'est imposé dans le moteur.

Le skill CICD utilise les outils session_delivery_start et
session_delivery_status. Un résultat COMPLETED ne transforme pas une release
SKIPPED en publication : présenter les étapes effectivement exécutées et leur
résultat. Les builds DIU opèrent sur le projet courant, qui peut inclure des
modifications postérieures au commit. L'installation relève séparément de CABU.

## Suivi de la clôture après la fin native

CAB poursuit la production des statistiques et la restitution de l’index du même RUN après la fin native. Le codeur relit le reçu terminal, l’état de l’index et le reçu d’archive lorsqu’elle est autorisée. Il suit les reprises proposées dans les droits déjà accordés. Un refus identifie le chemin ou l’effet protégé. Le codeur conserve le même RUN et les mêmes reçus.

La politique `archive_on_close` demande l’archivage automatique lorsque le développeur l’autorise. L’activation `post_close_cabu` conserve son parcours d’archivage et son reçu CABU.

## Clôture Git des RUN de codage

Lorsque la publication est autorisée, la clôture suit les reçus du cycle.
RCAM et RCAMP ne déclenchent aucune publication. Les anciens profils de
clôture Git requièrent le dernier snapshot de métadonnées :
STATISTICS.md du change, STATISTICS.md global et BLOCKERS.md pour une sortie
bloquée. CAB indexe immédiatement ces documents et conserve un reçu du commit
et de chaque forge. Le code non validé et les réservations étrangères ne sont
pas absorbés. Une sortie bloquée ne vaut pas réussite et ne ferme pas le change.
Les anciens RUN nécessitent une habilitation explicite ; leurs preuves et
mandats ne sont pas migrés silencieusement. Le commit final est exécuté par CAB,
pas par le LLM. Une réponse perdue impose la lecture du même reçu, sans rejeu.

Versions du projet, tags de version Git, tags et versions de release sont
produits sans v. Le défaut est PROJECT_VERSION ; une nouvelle version transmise
prime sur ce défaut. La compatibilité de lecture des anciens tags ne constitue
pas une autorisation d'en créer de nouveaux avec ce préfixe.

Sans publication ni livraison autorisée, les nouveaux RUN consignent la
version courante ou son absence à l’étape 5. Une autorisation tardive peut
imposer un retour à Versionning avant publication. Le développeur a priorité
sur le numéro retenu. Quand un choix est nécessaire, le codeur propose la
version selon le skill Version et l’orchestrateur la déclare en piloté via
`session_delivery_select_version`.

Avec NV, l’étape Versionning consigne la version courante. Les commits
explicitement autorisés restent sans tag. CICD et CICDF neutralisent NV dans
le même RUN et appliquent le parcours de livraison versionnée.
GIT et GITF publient les références Git du change ou du projet. Ils préservent
NV et excluent les artefacts. Sous NV, la preuve de publication identifie le
commit envoyé sur les forges.

## Prévol, rattachement et indisponibilités

Avant toute opération de codage, identifier le projet canonique, le change
autorisé lorsqu’il est connu, la session native réelle, le RUN et le profil CAB.
Vérifier les capacités nécessaires, obtenir le rattachement effectif et conserver
son reçu, ses identités et ses références de reprise. Pour les sessions directes,
utiliser l’interface CAB prise en charge pour leur agent ; pour les sessions
pilotées, vérifier le mandat autonome, ses chemins, ressources et critères.
Aucun fournisseur, modèle, compte utilisateur, HOME ou nom de projet n’est imposé.
Le compte root et tout autre compte compatible utilisent leurs identités et
emplacements effectifs ; la présence d’un binaire ne prouve pas la qualification.

Si le contrat, l’identité native ou une capacité essentielle manque, signaler
l’exception d’outillage et ne pas commencer le codage hors CAB. Le diagnostic
autorisé et les récupérations déjà couvertes peuvent continuer ; toute installation
ou extension non autorisée attend la décision applicable. Aucun identifiant, reçu,
profil ou résultat n’est inventé. Une panne en cours de RUN conserve ses effets
et ressources protégés ; la reprise suit CAB, sans rejeu.

Un canal de notification push indisponible reste distinct d’une boîte durable
opérationnelle : conserver les avis et les consulter aux frontières actives
prévues par CAB, sans prétendre qu’un message a été reçu. L’échec du seul rapport
statistique global automatique ne bloque pas une session CAB rattachée ;
conserver les données et les mesures inconnues, sans reconstruction implicite.
Une télémétrie quantitative indisponible ne supprime pas, à elle seule, un
rattachement CAB déjà vérifié ; signaler sa couverture sans inventer de compteurs.

## Interruption du worker de publication

Pour une livraison UNKNOWN, consulter le même reçu puis
`run.recovery.inspect` pour identifier les actions proposées. Ses
`next_actions` sont des indications de reprise du cycle. Pour une
livraison durable avant le premier effet, l’administrateur local utilise
`session.delivery.policy` avec `inspect_unstarted_delivery`,
`project_id`, `run_id` et `delivery_id`. CAB peut établir la fin d’un
worker ancien par son reçu serveur du passage exact si toutes les étapes
sont encore en attente, sans intention d’effet. Si la fin du worker ou
la concordance des références reste à établir, l’aperçu conserve la protection.

Si l’aperçu est prêt et autorisé, `reconcile_unstarted_delivery`
reprend les identifiants, un `request_id`, l’`expected_digest` et
l’`authorization`. CAB conserve le reçu initial et atteste
`FAILED_NO_EFFECTS`. Cette action ne déclenche aucun effet externe.
Ouvrir ensuite le passage `resume_stage` du même RUN, puis suivre
les reçus jusqu’à la clôture. Les preuves modifiées demandent leur
requalification. Les preuves d’un effet déjà émis suivent le parcours
de réconciliation correspondant.

## Action Changelog de l’étape 11

Sur un RUN dont l’ouverture de Publication retourne `changelog`, traiter
cette Action avant toute autre validation de publication. CAB calcule les
sources admissibles, décide s’il faut écrire et réserve le seul
`CHANGELOG.md` racine au codeur dans cette tentative. Les autres étapes
refusent sa réservation. Si l’état vaut `SKIPPED`, ne rien écrire ni créer.
Cette Action s’applique aussi au RUN qui ne publie pas.

Le fichier commence par `# Historique des versions`. Utiliser exactement
l’horodatage `AAAA-MM-JJ-HH-MM` fourni par CAB, pour la version et le change.
La version incrémentée ouvre sa rubrique sous le titre, au-dessus des
dernières modifications en attente. Reprendre le titre fourni dans `heading`
en joignant ses éléments par ` - `. CAB fournit `## VERSION - HORODATAGE - Publié`
quand le plan prévoit la construction et la publication d’artefacts.
Les publications Git seules et les publications d’artefacts différées utilisent
`## VERSION - HORODATAGE`. Les preuves de livraison restent celles de CAB.
Inscrire le bloc
`    - HORODATAGE - NOM-DU-CHANGE` avec quatre espaces et chaque modification
sur sa propre ligne sous la forme `        * description` avec huit espaces.
Lorsque la version est conservée, le bloc vient avant la dernière rubrique
de version. Conserver les entrées précédentes.

Pour `PENDING`, CAB crée le titre du fichier s’il manque. Le codeur rédige
les puces à partir des modifications du RUN. Lorsque CAB renvoie
`REFACTOR_REQUIRED`, reprendre le journal entier selon
`expected_structure` et les lignes indiquées. Recréer les rubriques de
version et les blocs de change. Les titres, listes et copies d’un journal
ne sont pas des descriptions de modification.

Consulter les spécifications archivées et les preuves Git datées pour
conserver les versions, les changes et les descriptions historiques.
Signaler toute date ou attribution non établie sans en inventer. Indiquer
les sources consultées lors de la validation. En cas de refus, relire
`changelog_review` dans le statut de la tentative et resoumettre le
document complet sur cette même Action.

Dans la même tentative de l’étape 11, appeler `session_git_finish_write`
pour ce fichier, puis `session_git_stage` avec le journal et les chemins
finaux qualifiés qui attendent leur indexation. Déclarer ensuite l’action `changelog`
avec `run_stage_action` depuis la session de codage. CAB contrôle le
squelette, la preuve d’indexation et l’empreinte au moment d’admettre la
publication. En cas de refus, corriger la seule Action avant de poursuivre
et relire son reçu. Un effet de publication incertain conserve ses
protections et son reçu. Une expiration récupérable reprend la même étape
avec le bail Changelog réservé par CAB. Si une livraison a déjà préservé le
journal, `publication.expiry.inspect` vérifie les preuves et
`publication.expiry.reconcile` peut libérer la reprise. La restitution du
passage vérifie ce reçu contre le HEAD et le Changelog. Une révision ultérieure
exige une nouvelle preuve. Le classement d’une
tentative sans effet conserve son étape et son reçu de blocage. Une entrée
d’index commune identique par objet et mode à la révision qualifiée reste
admissible. Une reprise avant livraison ferme la tentative
remplacée et son Changelog. Les opérations sont rattachées à la référence de
passage du reçu de livraison. Sur un RUN clôturé, l’administrateur peut
consulter `publication.history.inspect` et confirmer la réconciliation de
chronologie via `publication.history.reconcile`, sur l’empreinte de l’aperçu
et avec un identifiant de demande stable. Ce parcours conserve les reçus.


## Autonomie et priorité du profil courant

Avant codage piloté, développeur et orchestrateur tranchent les choix nécessaires
et cadrent change, critères, interfaces, ressources et décisions réservées.
L’autorisation initiale couvre les réalisations, essais, corrections, écritures
OpenSpec et rapports explicitement inclus. Le codeur gère ces opérations et la
coordination courante sans validation par commande, fichier, test ou sous-unité.
L’orchestrateur attend les exceptions ou le dossier final, avec les mécanismes
d’attente CAB ; aucune surveillance LLM périodique n’est ajoutée.

Les quatre motifs d’exception sont hors change, hors cadrage, outil nécessaire
absent et consultation web. L’accord d’exception est borné ; il ne crée aucune
permission ou ressource implicite. La revue finale examine code, critères, reçus,
révision et limites ; une demande de corrections rouvre le travail autonome.
En direct, l’agent reste codeur et valide ses travaux dans son mandat, sans
orchestrateur fictif ; les décisions réservées reviennent au développeur.

Cette branche prévaut pour les nouvelles sessions sur toute formulation
historique des sept prompts ou de leurs cadrages demandant une validation
intermédiaire, une permission par outil ou un mandat documentaire par fichier.
Ces procédures ne restent applicables qu’aux RUN historiques non migrés.
Une mise à jour du corpus ne migre aucun RUN actif : adoption explicite à
frontière sûre, identités et effets conservés, selon CAB.

Le rattachement obligatoire ne change pas les autorisations métier, les règles
Git, les critères d’archivage ou les conditions de terminaison propres au prompt.
La CI/CD de SCM/SCMP n’est pas importée dans les autres processus. La clôture
applique le profil CAB direct ou piloté au seul RUN éligible après les rapports
et contrôles requis, sans effacer les états des pairs.

## Responsabilités

| Mode | Propriétaire des déclarations et avis |
| --- | --- |
| SCM, CISM, ISM directs | L'agent qui réalise le mandat |
| SCMP, CISMP, ISMP sous mandat autonome qualifié | Le codeur, sous son identité native liée au RUN |
| Pilotage historique sans adoption autonome | L’orchestrateur, jusqu’au transfert explicite |
| ACSP autonome | Le codeur déclare, publie, reçoit et acquitte directement ; le parent arbitre les exceptions et réalise la revue finale |

Un résultat du codeur ne donne pas lieu à une publication concurrente par le
codeur et le parent. Une session autonome distincte conserve sa propre identité.
Le propriétaire ne s’attribue jamais l’identité d’un pair. Un transfert explicite
conserve les avis, acquittements et provenance historique, sans double propriétaire.
Avant codage, développeur et orchestrateur tranchent les choix nécessaires
d’interface, de priorité et de partage des ressources. Le protocole doit qualifier
la délégation et ses transports avant usage ; aucune capacité n’est supposée.

## Boucle commune

1. **Entrée et reprise** : identifier projet canonique, session native, RUN,
   mode et mandat ; charger le contrat CAB distribué applicable au mode invoqué et
   vérifier ses capacités. Réutiliser les identités et preuves de reprise.
   Rattacher la participation si le mécanisme est disponible et autorisé,
   puis consulter les avis conservés lorsque la session est active.
2. **Déclaration** : dès qu'un prérequis réel est identifié, déclarer son
   change, sa tâche ou sa capacité, le critère et la phase consommatrice.
   Les identifiants doivent rester stables ; un code de lot nécessite une
   attribution attestée. Une dépendance ne réserve pas le travail du fournisseur.
3. **Avant sélection et unité dépendante** : consulter les avis et vérifier
   dans les sources d'autorité les conditions réellement nécessaires à cette
   opération. Un change ouvert ou une ancienne alerte ne suffit pas à bloquer.
4. **Après validation utile** : publier un avis avec référence de preuve datée,
   portée exacte et, si disponible, empreinte. Distinguer contrat, réalisation,
   tests, livraison et activation. Sous mandat autonome, le codeur publie sans validation intermédiaire du parent.
   Les stades sont distincts : travail candidat, tests produits, acceptation finale,
   livraison et activation. Seuls leurs reçus d’autorité permettent de revendiquer
   les trois derniers. Un candidat peut servir aux essais autorisés sans valoir
   intégration acceptée. Utiliser le canal qualifié et les destinataires concernés.
5. **Traitement** : à réception, revalider ses propres critères. Consigner leur
   satisfaction, leur refus ou leur caractère non vérifiable. Acquitter un
   traitement achevé n'est pas valider la dépendance ; un contrôle empêché
   reste en attente et ne permet pas la poursuite dépendante.
6. **Avant pause ou clôture** : réconcilier les avis et effets incertains selon
   le protocole, conserver les preuves et appliquer les protections du mandat.
   Ne pas rejouer un envoi dont le résultat reste inconnu ni effacer les pairs.

Une consultation intervient aux frontières actives ci-dessus, sans sondage
périodique ni réveil d'une session en pause. Une reprise exige son autorisation
explicite et la revalidation des ressources. Réexaminer les dépendances lorsque
le périmètre, le contrat ou une preuve pertinente change.

## Politiques des mandats

- SCM et SCMP poursuivent les dépendances autorisées ; les extensions et
  spécifications hors périmètre sont préparées pour validation du développeur.
  Une dépendance seule ne déclenche pas un choix de pause ou arrêt.
- CISM/CISMP et ISM/ISMP poursuivent la recherche commune de candidats tant
  qu’aucune cible n’est adoptée et que le périmètre n’a pas été couvert. Ils
  conservent leur choix explicite de pause ou arrêt après épuisement des unités
  d’une cible imposée ou adoptée, ou absence de candidat démontrée. Les voies
  concrètes de déblocage sont présentées avant cette décision. La sélection
  progresse seulement jusqu’à une unité admissible ; après adoption, toutes
  les unités accessibles sont poursuivies. Toute demande d’interruption pour
  dépendance expose au développeur le bilan argumenté, les bancs autorisés et
  autres alternatives examinés, et la preuve d’impossibilité résiduelle selon
  l’obligation de réalisation de CISM. La décision reste explicite.
- ACSP autonome coordonne les unités dans son mandat ; seuls les dépassements
  de cadrage, d’interface, de priorité ou de ressources sont arbitrés par le parent.
  Un verrou temporaire ou une dépendance en réalisation ne déclenche pas une
  consultation systématique. Le codeur ne clôt pas seul la session et ne transforme
  pas un avis en approbation finale. Les profils historiques gardent leur relais.

Les mandats de lecture seule, permissions natives et réservations restent
applicables. Un avis n'accorde aucune permission, ne coche pas une tâche,
ne prouve pas la satisfaction d'un critère et ne lève aucune pause.

## Raccordement technique

CAB porte l'adaptateur `cab-session-coordination-1` : résolution et vérification
du contrat, commandes, états, stockage, transport, erreurs et réconciliation
restent définis dans ses références distribuées. Les prompts ne copient ni
ses scripts ni ses chemins d'installation. Aucun autre protocole ne remplace
CAB pour les sept processus de codage.

En direct, l'usage de la coordination ne crée pas d'orchestrateur et ne démarre
pas implicitement OpenCode ou les services de pilotage. Le suivi SGS du profil
direct CAB reste distinct de la télémétrie de pilotage.

Si une capacité accessoire manque alors que CAB reste rattaché, annoncer la
limite et poursuivre les unités indépendantes. Si l’adaptateur ou une capacité
essentielle manque, appliquer l’exception de prévol avant codage. Aucune
installation ou mise à jour non autorisée n’est implicite. Distinguer boîte persistante, notification native, traitement de l'avis
et satisfaction du critère. Une boîte disponible ne garantit pas un envoi natif.

## Preuves de raccordement

La qualification doit couvrir les échanges direct/direct, direct/piloté et
piloté/piloté, les exceptions et la revue finale ACSP au parent, les doublons,
l'indisponibilité, la
pause et la reprise explicites ainsi que le résultat natif incertain.
Les tests documentaires et les essais de transport isolés n'attestent pas à
eux seuls le comportement d'un agent consommateur en session réelle.


## Attentes et exceptions
Les codeurs échangent des avis ciblés sur les dépendances déclarées, sans conversation
permanente ni sondage LLM. Les attentes techniques sont mécaniques et ne conservent
pas de verrou partiel. Une preuve périmée reste non vérifiée. Un cycle est exposé ;
les travaux indépendants continuent. Un arbitrage insoluble dans les cadrages suit
l’exception hors cadrage ; toute extension de change reste explicitement autorisée.
Les consultations web et outils nécessaires absents conservent leurs exceptions.
Une pause explicite reste prioritaire ; un avis ne reprend jamais une session en pause.


## Revalidation d’une archive

RCAM ouvre un RUN direct et RCAMP un RUN piloté, avec l’archive réelle
identifiée et les critères de conformité de l’audit. Le cycle utilise les
étapes 1 Initialisation, 7 Vérifications, 8 Revue, 10 Nettoyage et 12 Clôture.
Les commandes d’audit s’exécutent à l’étape 7, dans l’atelier du RUN sous
/tmp/cab. Les reçus de test échoués sont conservés comme constats. Le plan de
finalisation vérifie les preuves de l’audit et de son rapport, ainsi que la
revue réservée en mode piloté. L’étape 10 doit être vérifiée pour tous les
essais, y compris ceux en échec. Un effet indéterminé conserve ses protections.
Le RUN conserve l’archive et ses décisions d’origine. La clôture d’un audit
ne déclenche ni nouvel archivage, ni modification de version, ni publication.

### Bail expiré après une avance de branche

Si un bail expiré bloque une transition après une avance Git, consulter
`run.recovery.inspect`. L’action `reconcile-expired-write` permet d’inspecter
l’aperçu puis de l’appliquer avec son empreinte et un identifiant stable.
Reprendre le même RUN au passage prévu par le reçu. CAB revérifie l’état
avant la transition. Une avance incompatible, un effet incertain ou une
réservation concurrente demande une résolution explicite.
Après le retour au Nettoyage, reprendre Publication et fusionner le brouillon
du journal avec l’historique scellé sur la tête courante sous son nouveau bail.

### Accueil et retrait d’un lot FCM ou FCMP

Le change d’accueil et le RUN portent le résultat des tâches. Déclarer les
chemins de retrait intégral approuvés au cadrage. L’étape 9 qualifie
l’archive d’accueil. Avant le Nettoyage du même RUN, mettre à jour
l’inventaire SGS. À l’étape 10, CAB exige la couverture intégrale par
archive. Les origines partiellement reprises restent présentes avec les
correspondances et le reste à traiter dans leur suivi des tâches. Le reçu
de retrait sert de preuve à la Publication et aux reprises du même RUN.
