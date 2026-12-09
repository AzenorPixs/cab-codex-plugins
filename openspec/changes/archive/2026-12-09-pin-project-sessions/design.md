## Données

Une colonne JSONB de `runs` contient les identifiants des comptes qui ont
épinglé le RUN. Une ligne de projection par épingle donne à Electric
une sélection par compte et projets autorisés. La modification et la mise à
jour de la projection sont atomiques. Le verrou du RUN protège les mises à
jour concurrentes. L’archivage conserve la même ligne RUN et les épingles.

## Interface

La page Sessions utilise une souscription commune aux trois onglets. Le
tableau Épinglées mélange les deux états. Le serveur applique la portée
et la recherche avant de paginer les résultats.

## Retour arrière

La migration est additive et démarre avec des épingles vides. Son inversion
retire la projection et la colonne et efface les épingles introduites.
