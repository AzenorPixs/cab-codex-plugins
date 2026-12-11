# Décompte des passages dispensés

La projection réutilise le passage non exécuté et les événements de début et de validation de la tentative. L’événement de début établit que CAB n’exige aucune tâche pour ce passage. L’événement de validation confirme la fin du passage. Le décompte reste un ensemble d’identifiants d’étape et les mesures continuent d’utiliser les états d’exécution existants.

Une migration de données reprend seulement les projections des RUN qui disposent de ces preuves. Elle ne modifie ni les passages, ni les reçus de clôture, ni les épingles existantes. Les nouvelles archives appliquent la règle d’épinglage au décompte corrigé.
