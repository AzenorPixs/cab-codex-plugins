# GIT — Publication Git

Version : 0.0.4

Autoriser la publication Git pour le change qualifié et indexé de la session. Cadrer un
RUN de livraison avec une preuve de publication du producteur CAB portant
sur Git. À l'étape Publication, indiquer `scope="change"` et suivre le même
reçu jusqu'à la confirmation sur les forges.

Lorsque CICDF est aussi confirmé, le RUN suit son périmètre projet et son
parcours de livraison des artefacts configurés. Les deux mandats restent
enregistrés.

Pour chaque chemin admissible
du périmètre que la session modifie effectivement, réserver le chemin avant
l’écriture et constater l’écriture. À l’étape 11, indexer le contenu final
qualifié sous son chemin archivé lorsque le change a été déplacé. Le
mandat autorise le contenu complet du fichier, y compris les changements
présents avant le RUN dans le dossier de travail ou dans l’index commun.
L’état préexistant seul ne demande aucune autorisation supplémentaire. Un
fichier seulement consulté ou réservé ne relève pas de cette publication.

CAB compare les preuves d’écriture et d’indexation avant le commit. Si une
réservation étrangère, un effet incertain ou une divergence de l’index commun
atteint le chemin, traiter le diagnostic CAB avant la publication.

CAB applique le versionnage du RUN. Si NV est effectif, conserver la version
courante à l'étape Versionning et publier la branche sans créer ni déplacer de
tag. Si le projet n'a aucun numéro, omettre la version dans le lancement.

Le mode Git seul exclut la construction, la publication et la vérification d'artefacts
Debian, Docker ou de release, ainsi que l'activation par CABU. Les validations,
réservations, preuves par forge, reprises et règles de clôture restent requises.
