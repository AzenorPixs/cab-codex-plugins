# Travail En Direct

Version : 0.3.3

Le mandat TED porte sur le déploiement actif de l’hôte. L’ordre est
obligatoire : modifier les fichiers réellement utilisés, vérifier cette
révision sur le service actif, puis reporter seulement les changements
vérifiés vers la racine d’écriture du projet.

L’invocation explicite de TED autorise les opérations TED couvertes par le
cadrage initial du RUN pour chaque profil admissible. CAB résout les preuves
d’autorité, les plans techniques, les réservations et les empreintes. L’agent
applique cette autorité sans demander de confirmation supplémentaire. Les
écarts de cible, de droits ou de périmètre reçoivent un diagnostic CAB.

Au prévol, déclarer la racine du déploiement, son marqueur de version, la
correspondance des fichiers, le consommateur HTTP local et les contrôles
fonctionnels attendus. CAB vérifie le consommateur, les versions, les
préimages, les droits et la possibilité de restauration. La version déployée
et la version source doivent être présentes et égales au prévol, pendant la
qualification et avant le report. Un refus suspend TED. Le travail en
atelier relève d’une décision distincte.

Le consommateur expose son identité, la racine réellement utilisée,
l’identifiant de son instance et l’empreinte des fichiers chargés. Déclarer
`consumer.origin`, `consumer.witness_path`, `consumer.name` et les chemins
HTTP des contrôles dans `checks`. Le consommateur et les contrôles doivent
être accessibles depuis l’hôte. Les réponses aux contrôles sont confrontées
aux empreintes attendues et à deux observations de la même instance.

Réserver le déploiement et appliquer les écritures sur l’hôte avec
`ted_host edit`. Recharger le consommateur lorsque son fonctionnement
l’exige. Demander `ted_host live_check` sur la cible active. CAB atteste la
révision et les contrôles déclarés sur le consommateur. Communiquer l’adresse
au développeur dès la bascule. L’agent n’a pas de vérification navigateur
obligatoire sous TED. Soumettre la même empreinte à `review`.

En cas d’échec, CAB vérifie les préimages et engage la restauration.
Après le rechargement éventuel, `confirm_live_restore` vérifie le retour
de la révision initiale sur le service actif. Une dérive concurrente ou
un effet incertain maintient la protection.

Après revue de la preuve active, réserver les chemins source et appeler
`report`. CAB vérifie une dernière fois la révision active, compare les
préimages source et vérifie les octets reportés. Sans ces preuves, le
report des fichiers sources reste bloqué. Pour les nouveaux RUN, le report et
la clôture TED préservent les versions des sources et du déploiement. Un
mandat de publication ou de livraison applique sa propre politique après
le report. L’hôte conserve sa version observée jusqu’à son activation.

Pour les fichiers Python du paquet CAB, CAB rattache les chemins et les
empreintes au cadrage du RUN et à l’autorité du demandeur. Le prévol utilise la racine `/usr/lib/cab`,
le marqueur `runtime-manifest.json` et le témoin
`/ted-actif/empreinte/<projet>/<RUN>/`. Il vérifie l’installation de
référence et l’autorisation exacte des chemins avant d’admettre l’écriture.

Pour des ressources Web générées, déclarer `deployment.profile=active-web`
et la liste `deployment.files` des sources autorisées du RUN. CAB résout
l’adaptateur du service sur l’hôte et vérifie que la construction initiale
correspond aux ressources servies. Préparer les éditions, puis appeler
`ted_host build` pour activer atomiquement la génération construite en atelier.
`live_check`, la revue et le report exigent la preuve de cette génération
sur le service actif. Une demande de restauration prend fin après la
vérification de la révision initiale sur ce même service.

Pour préparer plusieurs candidats d’un même portail, ajouter `deployment.concurrent=true`
au prévol `active-web`. Avec `deployment.stateful=true`, ce parcours accepte
le runtime CAB sous schéma PostgreSQL stable. L’étape 6 peut s’ouvrir sans
réservation du déploiement. Après les éditions, appeler `prepare_candidate`,
exécuter les contrôles du RUN dans l’atelier puis appeler `queue_candidate`.
Le statut distingue le candidat privé du service actif.

Reprendre l’étape 6 avec les `reservation_keys` indiquées par le statut.
`stage-ted-activation-queued` indique qu’un candidat prêt précède ce RUN.
Une fois le passage réservé, appeler `admit_candidate`. CAB compare les
préimages à la base qui reproduit le déploiement actif. Si le reçu indique
`candidate_requalification_required`, reprendre l’étape sans clés de
déploiement, puis reconstruire, retester et remettre le candidat en file.
`leave_queue` permet de retirer une demande en attente. Un conflit de
préimage exige une résolution avant une nouvelle qualification.

Après admission, appeler `build` et `live_check`, puis suivre la revue et
le report TED avec les mêmes clés. L’effet et sa restauration gardent les
preuves et protections du parcours actif jusqu’à une issue confirmée.

Pour une recette qui se termine dans le candidat, cadrer dès l’ouverture
du RUN direct les mandats TED et NV et `finalization.nature=private-ted-recipe`.
Le prévol utilise `active-web` avec `concurrent=true`. Préparer le candidat
avant les vérifications. CAB exécute les contrôles locaux sur ce candidat,
scelle leurs reçus en revue puis restitue l’atelier au Nettoyage. Après la
fin native, CAB génère `STATISTICS.md` par RUN et archive la session.
Ce parcours n’admet ni bascule ni report du candidat.

Si le déploiement comprend une migration PostgreSQL additive et réversible,
déclarer aussi `deployment.stateful=true`. Le prévol requiert un contrôleur
de confiance, réserve son périmètre et vérifie le point de restauration.
La recette atteste le Web, le runtime et le schéma effectivement utilisés.
Si une réponse à la bascule est perdue, relire l’état de la même opération.

Une migration gérée utilise le nom et les opérations déclaratives remis au
build. Les tables doivent appartenir aux ressources PostgreSQL du cadrage
initial. CAB compose le plan et vérifie le reçu du même contrôleur.

CAB associe l’adaptateur de son portail au projet de la livraison dont
CABU a attesté le paquet installé. Pour les autres services, l’administrateur
déclare l’adaptateur de l’hôte. Le prévol indique le prérequis effectivement
manquant et suspend TED si le service actif ne peut pas être qualifié.

Les RUN historiques gardent le profil et les reçus de leur admission.
Les profils de candidat isolé restent utilisables pour la qualification
explicitement cadrée en atelier.
