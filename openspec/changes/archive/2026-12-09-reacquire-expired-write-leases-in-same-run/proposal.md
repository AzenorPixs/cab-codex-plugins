## Pourquoi

Une écriture peut se terminer après l’expiration de sa réservation, ce qui empêche aujourd’hui la reprise si l’empreinte du fichier a changé. L’étape doit aussi rester reprenable si la liste des fichiers à modifier évolue.

## Changements proposés

- Reprendre la même étape du même RUN avec une nouvelle tentative et un lot ajustable dans le périmètre autorisé.
- Conserver les protections de la frontière Git et des effets incertains. Réserver le nouveau lot ensemble et vérifier les écritures à partir de nouvelles empreintes.
