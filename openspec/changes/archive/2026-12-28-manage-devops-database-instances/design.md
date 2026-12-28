## Identité et stockage

Identifier un cluster par sa majeure et son nom. Conserver ses réglages et ses observations horodatées dans PostgreSQL côté CAB. La route courte identifie l’unique cluster d’une majeure. Une route qualifiée par le nom identifie chacun des clusters en cas de coexistence.

## Changement de configuration

Valider l’adresse locale et le port, vérifier les écoutes de l’hôte et les ports attribués aux autres clusters, puis revérifier avant application. Après application, vérifier l’identité du cluster sur le nouveau point de connexion. Sur échec, rétablir les réglages précédents et vérifier leur effet. Conserver un état indéterminé lorsque la restauration ne peut pas être prouvée. Pour le serveur de CAB, exiger un parcours capable de qualifier la reconnexion de CAB et d’Electric et de préserver une voie de repli indépendante.

## Métadonnées des bases

Lire la taille et la localisation depuis les catalogues PostgreSQL, y compris les tablespaces utilisés. Dans le tablespace par défaut, le dossier d’une base est le dossier base suivi de son identifiant PostgreSQL, sous le répertoire du cluster.

Distinguer l’édition des droits sur la base de l’édition d’un rôle d’instance. Les mutations exigent un administrateur CAB et les privilèges PostgreSQL adaptés. Le mot de passe est saisi pour remplacement, puis exclu des réponses, des traces et de la projection. Le retrait des droits d’une base préserve le rôle et ses droits ailleurs.
