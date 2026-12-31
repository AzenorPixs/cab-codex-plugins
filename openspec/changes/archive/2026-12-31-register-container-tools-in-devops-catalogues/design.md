## Initialisation

Le relevé APT complète les entrées absentes à partir des identités des dépôts déjà connus. Il conserve les fiches existantes et ajoute `uidmap` à une fiche Docker CE du dépôt Docker si ce lien manque. Le lien Debian est choisi parmi les index Debian actifs, avec l’identité du dépôt Debian de base comme repli lorsque les index sont absents. Aucune source APT n’est activée par ce relevé.

Le catalogue GitHub reprend son initialisation idempotente. Compose utilise l’exécutable Linux et Dive le membre `dive` de l’archive Linux officielle. GitHub ne renseigne pas le digest des archives Dive v0.13.1. CAB retient les deux sommes SHA-256 du manifeste de cette release pour ses archives amd64 et arm64. La vérification avant installation garde le même mécanisme.

## Provenance OpenSpec

Les parcours d’ajout et d’édition restent définis par `manage-apt-packages-and-repositories-from-devops`, `manage-github-packages-from-devops`, `edit-devops-package-metadata-and-home` et `select-apt-repositories-by-debian-release`. Leurs archives et preuves historiques sont conservées. Seuls les critères relatifs aux nouvelles entrées sont requalifiés ici.

## Commande Docker Compose autonome

Après activation d’une release Compose, CAB expose son exécutable par un lien
sous `/usr/local/bin/docker-compose`, puis crée `/usr/bin/docker-compose`
vers ce chemin. CAB refuse les chemins occupés par un fichier ou un lien qui
ne lui appartient pas. Le contrôle lance `docker-compose --version` via le
lien système et compare la version à celle de la release. En cas d’échec, CAB
revient à l’activation antérieure et retire exclusivement les liens créés
par l’essai. À la désinstallation, CAB retire les liens qui désignent son
installation et préserve tout chemin tiers.
