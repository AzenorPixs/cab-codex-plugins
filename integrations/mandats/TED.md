# Travail En Direct

Version : 0.2.1

Le mandat TED porte sur le déploiement actif de l’hôte. L’ordre est
obligatoire : modifier les fichiers réellement utilisés, vérifier cette
révision sur le service actif, puis reporter seulement les changements
vérifiés vers la racine d’écriture du projet.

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
l’exige. Exécuter les essais métier et demander `ted_host live_check` sur
la cible active. CAB rejette une preuve périmée ou issue d’un autre
consommateur. Après réussite, soumettre la même empreinte à `review`.

En cas d’échec, CAB vérifie les préimages et engage la restauration.
Après le rechargement éventuel, `confirm_live_restore` vérifie le retour
de la révision initiale sur le service actif. Une dérive concurrente ou
un effet incertain maintient la protection.

Après revue et tests réussis, réserver les chemins source et appeler
`report`. CAB vérifie une dernière fois la révision active, compare les
préimages source et vérifie les octets reportés. Sans ces preuves, le
report des fichiers sources reste bloqué. Pour les nouveaux RUN, le report et
la clôture TED préservent les versions des sources et du déploiement. Un
mandat de publication ou de livraison applique sa propre politique après
le report. L’hôte conserve sa version observée jusqu’à son activation.

Pour les fichiers Python du paquet CAB, l’administrateur local peut
cadrer les fichiers et leurs empreintes finales avec
`ted.active_package.authorize`. Le prévol utilise la racine `/usr/lib/cab`,
le marqueur `runtime-manifest.json` et le témoin
`/ted-actif/empreinte/<projet>/<RUN>/`. Il vérifie l’installation de
référence et l’autorisation exacte des chemins avant d’admettre l’écriture.

Pour les déploiements qui génèrent leurs ressources Web ou modifient un
schéma de données, l’adaptateur du service doit établir les ressources
servies et la restauration avant le prévol. Les preuves portent sur le
site actif et les données de recette autorisées.

Les RUN historiques gardent le profil et les reçus de leur admission.
Les profils de candidat isolé restent utilisables pour la qualification
explicitement cadrée en atelier.
