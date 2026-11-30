# Conception

Le paquet contient deux répertoires de données sous `/usr/share/cab`. Une initialisation copie les fichiers dans l’état CAB. Les fichiers actifs stables permettent l’édition directe et les redémarrages sans perte de contenu.

PostgreSQL projette les octets UTF-8 et le SHA-256 de chaque fichier. Les fichiers répertoriés dans les sections de catalogue deviennent des actions typées. L’écriture Web compare l’empreinte attendue, publie le fichier Markdown et reprojette le résultat. Le cadrage conserve le texte et l’empreinte de chaque action sélectionnée.

L’export prévisualise les différences avant application dans un dossier désigné. L’écriture dans un dépôt participe au parcours des écritures autorisées de CAB. Les effets natifs, dont le commit, la livraison et la mise à jour de l’hôte, conservent leurs contrôles.
