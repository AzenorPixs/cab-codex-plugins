# Distribution des modèles de projet

La recette `build/debian-package.json` associe `integrations/templates` à `/usr/share/cab/templates` comme pour les deux corpus existants. Chaque modèle est une copie exacte de la racine du projet `template`, versionnée par CAB. La construction fonctionne à partir de ces copies embarquées.

Les modèles sont des fichiers publics du paquet Debian. Ils sont disponibles pour les consommateurs sous leur nom d'origine, y compris le fichier caché `.gitignore`. L'installation ne déclenche aucune application de modèle à un projet.
