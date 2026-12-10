# Conception

L'ouverture relative au descripteur de la racine sélectionne `dockerfile` puis, uniquement si ce nom est absent, `Dockerfile`. Les contrôles existants de chemin et de fichier régulier s’appliquent au candidat retenu. Le nom contrôlé est réutilisé pour `--file`. Le constructeur effectue la sélection dans la racine effective, après la préparation de l’instantané Git quand il existe.
