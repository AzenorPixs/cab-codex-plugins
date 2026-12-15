# Conception

Une opération `create-table` déjà approuvée avec `electric: true` peut aussi déclarer `derived_projection: true`. La table ne contient que les champs publics reconstruisibles. L’identité de réplication intégrale et les droits Electric sont limités à cette projection. Le plan ne publie pas la table métier.

Un plan `add-columns` peut désigner les nouvelles colonnes dérivées par `derived_columns`. L’inverse peut retirer la projection peuplée qui a été créée par l’opération et les seules colonnes déclarées reconstruisibles. Les tables ordinaires et les autres nouvelles colonnes restent protégées lorsqu’elles sont renseignées. CAB compare le schéma attendu avant la mutation et vérifie l’inverse dans la transaction PostgreSQL. L’identité de l’opération et les empreintes des fichiers restent obligatoires.

La recette existante PostgreSQL et Electric vérifie le contrat historique, la publication bornée, la restitution après lecture et remplissage et la reprise sur le reçu d’origine.
