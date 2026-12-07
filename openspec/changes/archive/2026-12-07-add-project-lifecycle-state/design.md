# Conception

`project.env` reste la source de vérité. La colonne nullable
`projects.project_state` et les métadonnées Electric sont alimentées dans la
même transaction. Un projet historique sans valeur reste à déterminer.

Le LLM examine le périmètre et les sources validées puis propose un état motivé.
CAB fournit des observations corrélées au projet et vérifie leur concordance
avec l’état proposé. La confirmation se lie à la révision des observations et
du fichier. CAB ajoute la seule clé absente via le mécanisme existant de
comparaison d’empreinte et relit le fichier avant de synchroniser. Une valeur
présente, une contradiction ou une preuve indisponible bloque l’initialisation.

Le bloc Configuration réutilise la souscription Electric du projet. Le
dialogue présente les codes anglais et les descriptions françaises dans
l’ordre du parcours et distingue la ligne courante.

Le retour applicatif conserve la déclaration dans `project.env`. La migration
inverse retire uniquement la colonne dérivée.
