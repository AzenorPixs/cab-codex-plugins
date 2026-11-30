## Commit local

Le commit couvre tous les chemins non ignorés, y compris les changements
préexistants. Depuis la racine du dépôt, `git add -A -- .` indexe l'état
complet sans lecture du contenu ni ajout forcé. La branche locale doit
correspondre à `LOCAL_DEFAULT_BRANCH` et les écritures concurrentes doivent
être stabilisées avant l'indexation. Si un chemin ignoré déjà suivi reste
indexé, le commit est bloqué sans désindexation automatique.

## Publication distante

Chaque destination configurée reçoit le même commit, dans l'ordre Forgejo,
GitHub, GitLab. Le push forcé cible exclusivement la branche déclarée et
remplace son état distant, qu'il soit identique, en avance ou divergent.
Après le push, la branche est vérifiée contre le SHA local. Un échec ou un
résultat non vérifiable bloque les étapes suivantes.

## Ordre de clôture

L'archivage, les statistiques et le nettoyage conditionnel du bilan de
blocage précèdent toujours le commit local. Les authentifications, extractions
filtrées de configuration et rapports restent régis par les sections
existantes des prompts.
