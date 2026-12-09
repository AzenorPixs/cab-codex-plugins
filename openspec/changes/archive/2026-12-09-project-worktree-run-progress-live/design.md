## Source des tâches

Les RUN isolés conservent une observation propre à leur lien de session.
CAB résout le worktree enregistré, vérifie son identité et surveille les seuls
chemins OpenSpec utiles. Les RUN partagés continuent à lire le change canonique.
La projection PG alimente le tableau et signale les mises à jour du détail.

Après livraison, le commit et les empreintes des fichiers déplacés identifient
la source publiée. La réconciliation manuelle reste admise pour les RUN qui
la portent. En cas d’indisponibilité, la dernière observation reste visible
avec son état. Les tâches ne modifient aucune preuve ni validation du RUN.

## Validation

Vérifier deux worktrees d’un même change, une session partagée, un remplacement
atomique de tasks.md, l’archive publiée sans copie locale et l’actualisation
du détail à compteur identique.
