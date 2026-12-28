## Identité et propriété

L’identifiant PostgreSQL de CAB est `cab_app`. Django, la sauvegarde et Electric lisent sa configuration commune. Electric conserve son secret de service distinct du mot de passe PostgreSQL. La configuration des messages PostgreSQL en locale C reste limitée à la base CAB. L’administrateur PostgreSQL provisionne le rôle et la réplication pendant l’installation.

## Conversion

L’installation neuve donne la propriété de la base, des objets applicatifs et de la publication à `cab_app`. Les anciens noms nécessaires aux migrations historiques peuvent exister comme rôles sans connexion.

Pour une base existante, l’installateur valide la cible, le slot et le compte applicatif. Il conserve le mot de passe applicatif, transfère les propriétaires et retire la connexion et la réplication des anciens rôles CAB dans une transaction. Il enregistre ensuite la configuration commune et reprend les migrations et la réconciliation. La reprise utilise le même mot de passe applicatif si elle intervient entre la transaction et l’enregistrement de la configuration.

L’installateur conserve la publication existante et son périmètre de réplication. Les routes de synchronisation publiques continuent de borner les tables et les colonnes que les clients peuvent demander. La conversion ne supprime ni slot ni stockage Electric.

## Repli

Un échec de la transaction de conversion annule les transferts et les changements de rôles. La procédure de repli après conversion est une restauration hors ligne sur un cluster isolé d’abord, à partir de la sauvegarde de la base et des rôles et de la configuration de la version précédente. La réinstallation à elle seule ne rétablit pas les comptes historiques.
