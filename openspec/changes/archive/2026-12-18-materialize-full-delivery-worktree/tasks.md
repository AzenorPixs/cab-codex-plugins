# Tâches

## 1. Capture et worktree de publication

- [x] Matérialiser l’arbre intégral admissible pour GITF et CICDF avec contrôle de concordance et provenance du candidat.
- [x] Vérifier la préservation des sources initiales et la protection des index, conflits et effets concurrents.

## 2. Fusion, retrait et reprise

- [x] Attester la fusion locale au premier passage de Publication puis revenir au Nettoyage sur le même reçu.
- [x] Retirer et vérifier le dossier, l’enregistrement et les références temporaires propres au worktree.
- [x] Reprendre la Publication sur le commit attesté après Nettoyage et réconcilier les reprises partielles sans répéter la fusion.

## 3. Qualification et documentation

- [x] Vérifier la capture, la matérialisation et l’intégration sur un dépôt de recette, y compris les sources externes à CAB, les modifications indexées et non indexées et les suppressions.
- [x] Vérifier la concurrence, la divergence, l’interruption pendant le retrait et la reprise.
- [x] Vérifier les deltas OpenSpec et la cohérence des cadrages, puis archiver le change qualifié.

## Preuves

- Recette Git et reçus de retrait/reprise : `STAGE-1208-12-worktree-publication`, cinq tests réussis dans l’atelier CAB.
- OpenSpec strict : `STAGE-1208-12-openspec`, code de retour 0.
- Compilation Python : `FULL-WORKTREE-PYCOMPILE`, code de retour 0 pour les quatre modules.
