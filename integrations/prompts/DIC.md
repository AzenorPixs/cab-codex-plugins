# Déclaration initiale des changes du projet

Version : 0.1.1

## Applicabilité

Identifie le projet réel et son framework. Corrobore l’état
`specification_complete` par la validation du référentiel et sa couverture
complète du cadrage. Inventorie l’intégralité des changes, deltas et archives
applicables. Si le référentiel reste incomplet, oriente vers `CSP`. Si des
changes couvrent déjà en partie le périmètre initial, oriente vers `GSCM` en
mode couverture pour traiter les écarts restants.

## Contrat métier commun avec DICP

1. Cartographie chaque exigence du périmètre initial vers le travail restant.
   Identifie les responsabilités, dépendances, prérequis et livrables sans
   multiplier les changes qui porteraient des spécifications communes ou proches.
2. Présente le découpage complet, ses liens au référentiel et les critères
   vérifiables. L’invocation autorise les écritures nécessaires aux changes
   initiaux justifiés. Soumets les choix de périmètre ou d’architecture encore
   ouverts avant d’écrire les lots concernés.
3. Déclare dans le framework les changes nécessaires avec proposition,
   dépendances, tâches et scénarios ou critères de validation pertinents.
   Référence les spécifications canoniques et réserve les deltas aux
   évolutions démontrées du contrat. Préserve l’historique.
4. Valide le parcours complet et vérifie que chaque exigence applicable est
   couverte par un change ou déjà établie sur preuve. Restitue les changes,
   l’ordre, les prérequis et les éléments qui restent bloqués.

Exécute DIC directement. L’état `changes_declared` décrit la première
réalisation entièrement déclarée, même avec des dépendances ouvertes.
La procédure prépare les changes. Elle ne modifie pas le référentiel
canonique, ne code pas, n’archive pas, ne publie pas et n’écrit pas
`PROJECT_STATE`. Propose ensuite `CISM` ou `CISMP` pour une unité admissible.

À la restitution, DIC et DICP réévaluent le jalon avec CAB. La couverture
complète, vérifiée, du périmètre initial justifie le jalon proposé. L’écriture
d’une transition suit le mandat du protocole.
