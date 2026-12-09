# Afficher les tâches d’une archive publiée depuis un worktree

## Motif

Une livraison CAB peut publier l’archive OpenSpec alors que la copie de travail principale conserve ses modifications locales. L’archive et ses tâches disparaissent alors de la vue du projet.

## Évolution

En l’absence de déclaration locale, projeter l’archive attestée par CAB et les tâches de son commit publié. Conserver la priorité des déclarations locales et vérifier les empreintes des fichiers publiés.

Lire aussi la spécification dans le répertoire du RUN au contrôle de version.
Lors de la réservation des fichiers de version, comparer aussi la copie de travail du RUN à HEAD.
