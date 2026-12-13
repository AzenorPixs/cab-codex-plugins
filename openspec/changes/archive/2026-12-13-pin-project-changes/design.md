## Identité et persistance

Chaque entrée du catalogue dispose d’une identité d’épingle. La projection conserve l’identité d’une ligne existante et reprend celle du change ouvert lorsque le rattachement de la source archivée est attesté. Les autres sources gardent une identité propre.

La table PostgreSQL enregistre le compte, le projet, le change et cette identité. Les opérations utilisent les droits du projet et valident la présence de la source dans le catalogue. Le flux Electric est borné au compte et au projet accessible.

La migration PostgreSQL ajoute la table et la publication de la projection. Le plan TED prépare l’inverse sur la seule table introduite et protège toute restauration si des épingles subsistent. La recette vérifie les empreintes Web, runtime et schéma du même service actif.
