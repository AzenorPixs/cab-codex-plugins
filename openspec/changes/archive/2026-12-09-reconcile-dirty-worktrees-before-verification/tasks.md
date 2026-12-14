## Réalisation

- [x] 1. Réconcilier une avance compatible avant Vérifications en préservant les octets et les preuves.
- [x] 2. Vérifier les modifications compatibles dans un même fichier et le refus sans écriture sur conflit réel.
- [x] 3. Valider le delta, mettre à jour le cadrage et préparer l’archivage.

Recette Git isolée réussie (CAB 2146) et OpenSpec strict réussi (CAB 2147).

## Reprise partielle

Le change `resume-publication-from-verified-boundaries` reprend la comparaison à trois voies du worktree et la qualification de la nouvelle base. Voir les tâches et preuves de sa [proposition](../2026-12-14-resume-publication-from-verified-boundaries/proposal.md) après archivage. Le présent change conserve le rapprochement des worktrees sans index privé ouvert, ses tâches, ses preuves et ses statistiques.
