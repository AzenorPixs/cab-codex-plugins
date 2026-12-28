## Premier démarrage et migrations

L’amorçage Web crée le rôle de connexion `cab` et lui donne la propriété de la base. Les migrations historiques qui référencent le compte doivent accepter aussi l’identité utilisée par une installation neuve. La configuration commune du rôle sert à Django, à la sauvegarde et à Electric.

## Mise à niveau et reprise

Le parcours Debian prépare une sauvegarde privée avant de renommer le rôle. Il s’appuie sur le renommage PostgreSQL afin de conserver l’identité du rôle, les droits et la propriété des objets existants. La transaction convertit aussi les installations à rôles distincts encore prises en charge. La publication et le slot Electric restent en place.

Une collision de noms empêche la conversion. Le rôle renommé est vérifié avec le mot de passe déjà configuré avant l’enregistrement de la nouvelle identité dans la configuration. Si PostgreSQL a validé le renommage mais que la configuration ne l’a pas encore enregistré, une reprise vérifie le nouveau rôle et termine l’enregistrement. La sauvegarde antérieure à cette évolution reste disponible pour un repli hors ligne.

L’archive `unify-cab-postgresql-account` fournit les critères de propriété, de restauration et de reprise Electric. L’archive `fix-electric-slot-restart` fournit les protections du slot. Les archives restent des preuves historiques.
