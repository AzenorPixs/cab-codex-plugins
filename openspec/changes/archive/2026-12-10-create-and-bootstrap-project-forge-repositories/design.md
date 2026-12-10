# Conception

Le commit local CAB détecte le premier commit sous sa protection Git. Après le succès du commit, CAB applique une opération de création privée et vide aux seules forges configurées pour lesquelles une observation authentifiée établit l’absence. Le résultat Git et les résultats des forges sont exposés séparément. Le prévol de synchronisation utilise la même opération de création.

L’observation distingue l’identité exacte du projet distant, la visibilité et les références Git annoncées. Une erreur HTTP 404 doit être corroborée par une preuve que le jeton peut observer le namespace concerné, y compris ses dépôts privés. Un résultat incomplet reste non vérifiable. Les diagnostics sont issus d’une liste de codes contrôlés par CAB.

Le prévol fixe l’identité de configuration, le SHA local, la branche, les noms et identifiants des tags et l’état distant. CAB relit les références avant envoi. Le push utilise une transaction Git atomique et exige l’absence des références que CAB va créer. Si une référence hors envoi est créée pendant cette transaction, la lecture finale signale la divergence dans le reçu et la tentative reste à réconcilier. L’alignement d’un dépôt alimenté conserve son parcours existant.

Les trois phases se suivent dans un reçu propre à la forge et au dépôt. Une création confirmée permet la reprise du premier envoi sur l’identité distante vérifiée. Après perte de réponse, les lectures de réconciliation font autorité avant toute nouvelle mutation. Un identifiant de dépôt ou un aperçu devenu divergent interdit la reprise directe.
