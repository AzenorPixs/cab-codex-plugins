# Afficher les étapes réellement terminées dans les sessions CAB

Code non attribué.

## Motif

La colonne Étape assimile le rang de la dernière étape au nombre d’étapes terminées. Pour le RUN `SCM-INCIDENTS-UI-20261207`, la clôture historique affiche donc 12/12 alors que dix étapes disposent d’un passage terminé et borné.

## Périmètre

- Compter les étapes terminées une fois par RUN et afficher la dernière étape jouée sur une deuxième ligne.
- Persister le résultat par RUN dans la session de codage et le propager par Electric.
- Épingler dans le compte du propriétaire tout RUN au décompte vérifiable incomplet lors de l’archivage, y compris lors de la reprise des archives existantes.

Les archives sur les bornes, les totaux de sessions, les épingles personnelles et les registres d’incidents conservent leurs preuves et leurs chemins.
