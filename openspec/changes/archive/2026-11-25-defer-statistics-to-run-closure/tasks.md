## 1. Cycle et clôture

- [x] 1.1 Introduire le profil de cycle avec passage vacant et horodaté à l’étape 10.
- [x] 1.2 Clore la collecte sur les fins natives attestées et produire les deux rapports à la fin de Clôture sans effet Git.

## 2. Publication

- [x] 2.1 Inclure tous les rapports admissibles du projet avec vérification du snapshot Git, pour les deux périmètres de publication.

## 3. Qualification

- [x] 3.1 Vérifier les nouveaux RUN et la compatibilité du profil précédent, les reprises et les reçus de publication et de clôture.

Qualification isolée en atelier CAB par les suites `check_session_cycle_summary.py`
et `test_delivery_scopes.py`. La recette du cycle sur un nouveau RUN installé
est prévue au prochain protocole CAB.

## Reprise partielle

Le change `reconcile-published-worktree-before-closure` reprend la distinction entre les fichiers source publiés et les rapports générés à la Clôture. Voir les tâches et preuves de sa [proposition](../2026-12-14-reconcile-published-worktree-before-closure/proposal.md) après archivage. Le présent change conserve la collecte native, la génération des deux rapports et leur inclusion à une publication ultérieure, ses tâches, ses preuves et ses statistiques.
