## Stockage et synchronisation

Le fichier `/etc/cab/cab.json` fait autorité. La table `administration` contient une ligne pour les réglages des projets. Sa forme Electric est réservée aux administrateurs et limitée aux quatre réglages et à leur révision.

Le service détecte les changements du fichier et réconcilie la ligne à partir des valeurs explicites ou des défauts. L’enregistrement dans CAB utilise le verrou de configuration existant et contrôle la révision des réglages. Il publie la projection après l’écriture atomique du fichier. Si cette dernière précède un échec PostgreSQL, le service reprend la projection depuis le JSON. Une lecture invalide laisse la dernière ligne valide disponible.

La migration de retour retire la table et sa participation à la publication PostgreSQL. Le JSON reste disponible pour la version antérieure. La racine par défaut est affichée même avant la création du dossier. Les contrôles POSIX applicables au catalogue sont effectués lors de son utilisation.
