# Réconcilier le Web installé par le paquet Debian CAB

Les mises à jour successives ont laissé des fichiers Web historiques et un répertoire assets appartenant au compte de développement. Le contrôle TED exige l’arborescence publique exacte du manifeste et des propriétaires sûrs.

L’installation vérifie les fichiers déclarés par le paquet et déploie leur seule génération dans un répertoire public appartenant à root.

La livraison complète qualifie la version dans les sources, conserve le project.env principal et écarte les anciennes copies locales déjà remplacées dans Git sur preuve de projection en attente.
