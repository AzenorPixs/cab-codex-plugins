## Tâches

- [x] 1. Spécifier le mode exécutable dans la preuve de réconciliation.
- [x] 2. Observer la politique Git locale et lier son état à l’aperçu de libération.
- [x] 3. Vérifier la libération sans modification des permissions et les refus sur divergence.

## Vérifications

La recette CAB a exécuté le parcours d’aperçu et d’application sur un dépôt Git de test et un registre isolé. Le fichier est resté en mode 0770 avec `core.fileMode=false`. Les octets de la source et de l’index privé ainsi que les références Git sont demeurés identiques lors du passage à RELEASED.

Les cas de mode suivi divergent, d’aperçu périmé, de politique Git invalide, de contenu différent et de lien symbolique ont été refusés. La valeur par défaut de Git et les bits d’exécution du groupe ont également été vérifiés.
