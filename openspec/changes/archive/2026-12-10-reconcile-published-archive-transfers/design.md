# Conception

Dans le périmètre du delta publié, chaque fichier local doit correspondre
à l’entrée du parent ou à l’entrée publiée. Une vraie divergence conserve
la protection. Construire un index temporaire représentant ces préimages,
rafraîchir ses entrées puis faire le report par Git. Vérifier la révision
appliquée avec l’index partagé conservé.

Sur un retrait GIT, vérifier la projection complète du commit même si
l’archive d’origine a déjà disparu lors d’une tentative antérieure.
La réconciliation SGS ne s’applique qu’après cette vérification.
