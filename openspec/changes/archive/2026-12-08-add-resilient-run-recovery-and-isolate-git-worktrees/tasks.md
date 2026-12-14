# Tâches

## Lot 1 — Protocole et reprise sur preuves

- [x] 1.1 Exposer l’inspection, l’aperçu, l’application et le suivi sur le même RUN, avec autorité vérifiée, empreinte d’état et reçu idempotent.
- [x] 1.2 Enregistrer un refus terminal avant lancement sur preuves et conserver les résultats indéterminés sous protection.
- [x] 1.3 Réutiliser le rattachement natif vérifié pour la publication d’un RUN direct parallèle.
- [x] 1.4 Réconcilier les baux expirés après une publication attestée et terminer les passages sans rejouer les effets.
- [x] 1.5 Qualifier les cas de perte de réponse, double appel, redémarrage, identité incompatible et état modifié après aperçu, en direct et en pilotage.

## Lot 2 — Worktrees et réconciliation des branches

- [x] 2.1 Cadrer, créer et rattacher le worktree GIT ou CICD, puis protéger sa base et sa branche privée jusqu’à restitution vérifiée.
- [x] 2.2 Préserver la provenance des fichiers préexistants admissibles, les chemins du mandat et la compatibilité des RUNs hérités et mandats projet.
- [x] 2.3 Tracer les déplacements OpenSpec avant l’archivage, vérifier la couverture de publication et réconcilier une omission prouvée avant commit.
- [x] 2.4 Préparer et requalifier le candidat sur la tête courante, présenter les conflits exacts et protéger les mises à jour locales et distantes par comparaison d’état.
- [x] 2.5 Reprendre le même reçu après interruption ou résultat partiel et vérifier la source immuable du build CICD et les effets GIT sous NV.
- [x] 2.6 Exécuter la recette de bout en bout du change et vérifier la clôture, SGS et la restitution des ressources.
- [x] 2.7 Préparer la cible CAB 4.0.0 et le contrat de vérification de livraison et d’activation.

La livraison CICDF et l’activation CABU sont contrôlées après archivage avec les reçus du RUN.

## Reprise partielle

Le change `reconcile-published-worktree-before-closure` reprend la restitution sûre du worktree et la reprise sur le même RUN. Voir les tâches et preuves de sa [proposition](../2026-12-14-reconcile-published-worktree-before-closure/proposal.md) après archivage. Le présent change conserve le rattachement natif et la reprise des autres effets Git, ses tâches, ses preuves et ses statistiques.
