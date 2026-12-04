# Travail En Direct

Version : 0.1.1

Au prévol du RUN, fournir à `ted_host` le répertoire absolu du projet
déployé sur l’hôte, le chemin relatif du marqueur public de version et la
correspondance entre les fichiers source cadrés et leurs fichiers déployés.
CAB vérifie la version, les droits du codeur et un point de restauration
avant de réserver le déploiement. Un motif d’inadmissibilité rétablit le
parcours d’exécution habituel du RUN.

Pour un déploiement qualifié, utiliser `ted_host` pour appliquer les
modifications sur l’hôte et le contrôle de test du RUN pour les vérifier
directement dans le déploiement. Fournir l’empreinte de l’état testé à la
revue TED. En cas d’échec, demander la restauration du déploiement sur le
même RUN. Une dérive suspend l’intervention concernée.

Après acceptation de la revue, réserver les fichiers source à reporter et
demander le report. CAB copiera les contenus revus et contrôlera leur
empreinte. Terminer l’écriture source selon le protocole du RUN.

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
correspondance à `ted_host`. CAB qualifie son manifeste officiel et la
projection du catalogue actif. Les fichiers du paquet restent protégés.
Les modifications, le contrôle d’empreinte, la restauration et le report
suivent les reçus du même RUN.
