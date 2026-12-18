# Créer un worktree de publication pour les livraisons intégrales

## Objectif

Matérialiser le candidat de chaque nouvelle publication CICDF ou GITF dans un worktree dédié au reçu. Utiliser toutes les modifications admissibles du projet, indépendamment de leur origine, puis fusionner localement, nettoyer et reprendre la publication sur le commit attesté.

## Périmètre

- Réutiliser la capture intégrale de la copie de travail, de l’index commun et des index de session admissibles.
- Étendre au worktree de publication la séquence Nettoyage (10), fusion locale en Publication (11), retour au Nettoyage (10), puis reprise de la Publication.
- Vérifier le retrait du dossier, de l’enregistrement Git et des références temporaires propres au worktree. Protéger les ressources encore utilisées ou dont l’état reste incertain.
- Conserver le parcours Git seul de GITF et la construction CICDF à partir du commit attesté.

## Sources reprises

Le change reprend la capture définie par `manage-native-builds-and-full-delivery`, `preserve-published-worktree-sources-in-cicdf` et `exclude-closed-session-indexes-from-full-delivery`. Il étend l’isolation de `enable-concurrent-project-deliveries` et la séquence documentée dans `align-cab-session-branches`. La dispense du worktree de codage de `enforce-no-required-worktree-for-full-delivery` reste applicable. La réconciliation reprend les garanties de `reconcile-cicdf-candidate-conflicts` et de `resume-publication-from-verified-boundaries`. Les archives conservent leurs tâches, preuves et périmètres historiques.
