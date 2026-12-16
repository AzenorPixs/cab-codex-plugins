# Conception

La grille est propre à Administration → Projets. Elle s’empile si la zone de contenu ne peut accueillir deux colonnes.

Une migration réversible initialise l’entrée `project-default-license` dans `administration`. Son identifiant de licence référence un nom du catalogue à l’enregistrement. La source PostgreSQL est indépendante de la ligne `projects` synchronisée depuis le JSON. Une écriture invalide laisse la préférence en place. La reconstruction du catalogue conserve la préférence et signale une éventuelle licence devenue indisponible.

La préférence est administrée séparément du formulaire POSIX. Son usage par la création effective d’un projet pourra être spécifié ultérieurement.
