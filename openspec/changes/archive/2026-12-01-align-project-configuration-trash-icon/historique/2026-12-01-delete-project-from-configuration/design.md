# Conception

La corbeille apparaît sur la carte Configuration pour l’administration. Une fenêtre modale recueille les choix et une seconde présente le nom du projet, les effets choisis et le chemin absolu si le dossier est concerné. L’annulation ferme le parcours. Le serveur authentifie l’administration, lie la confirmation aux choix et à l’inventaire courant, puis revalide le projet avant tout effet.

La purge SQL traite les enregistrements appartenant au projet et leurs dépendances dans une transaction. Une référence étrangère, une opération active ou un effet indéterminé fait refuser l’opération. Les identités et relations des autres projets restent préservées.

L’option disque concerne le dossier canonique enregistré par CAB. Le serveur vérifie sa position, son identité et l’absence de chevauchement avec un autre projet. L’effacement ne suit pas les liens symboliques ni les points de montage. CAB distingue un refus avant effet et une suppression dont le résultat doit être réconcilié. Toute suppression confirmée est irréversible.
