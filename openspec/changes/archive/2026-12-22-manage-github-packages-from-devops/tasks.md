## Réalisation

- [x] 1. Créer le catalogue PostgreSQL et les entrées par défaut.
- [x] 2. Exposer l’ajout, la vérification des releases et les opérations confirmées.
- [x] 3. Afficher le tableau, la recherche, la navigation et les overviews.
- [x] 4. Qualifier la migration, les parcours et la publication Git NV.

Sous-lot `manage-github-packages-from-devops`, code non attribué.


## Qualification du 22 décembre 2026

Le runtime, le schéma PostgreSQL et le Web actifs sont attestés par le RUN
`SCM-DEVOPS-GITHUB-PACKAGES-20261221`. Les reçus
`STAGE-1245-8-github-engine` et `STAGE-1245-8-github-web` couvrent
la migration et son retour sur PostgreSQL isolé, le filtrage des releases
OpenCode 2.x, la confirmation et les reçus de désinstallation avec
préservation des données, ainsi que la présentation et la recherche
dans Chromium et Firefox sur le bundle servi.


## Vérification après report TED

Le catalogue actif conserve les métadonnées des deux entrées par défaut
dans `devops_github_packages`. PostgreSQL restitue OpenCode CLI local
2.6.6 et Github 2.6.7, sur le canal 2.x. Pour Codex CLI, il restitue
la version locale 0.179.0 et le diagnostic d’indisponibilité.

Les requêtes publiques Github pour `openai/codex` avec 30 releases
renvoient des pages de plus de 12 Mo alors que la lecture locale est
bornée à 4 Mio. Le point d’entrée de la dernière release stable renvoie
`rust-v0.179.0` et un artefact CLI avec un SHA-256 publié. Adapter la
sélection à la taille de réponse, puis vérifier à nouveau les deux
sources réelles. Le moteur TED de CAB 4.27.12 protège le candidat déjà
reporté. Le RUN est conservé avant archivage et publication.


## Requalification sur CAB 4.27.14

CCAB-CAB-TED-REPORTED-REQUALIFICATION-20261222-01 a permis le rapprochement
des écritures et la réouverture du même RUN. L’opération TED conserve la
migration 0096 déjà appliquée et la même empreinte PostgreSQL. La requête
directe pour une release admissible et le repli générique par tags sont
attestés par `STAGE-1245-13-github-engine`. Le parcours Chromium et Firefox
du portail est attesté par `STAGE-1245-13-github-web`.

Le catalogue actif restitue Codex CLI 0.179.0 en local et sur Github.
OpenCode CLI est détecté localement à 2.6.6 et Github publie 2.6.7 sur
le canal 2.x. PostgreSQL conserve les deux observations avec la révision 2
du collecteur. La lecture des versions ne télécharge aucun artefact.
