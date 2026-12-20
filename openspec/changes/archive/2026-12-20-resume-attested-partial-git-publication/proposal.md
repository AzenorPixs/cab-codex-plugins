# Reprendre une publication Git déjà attestée sur certaines forges

## Why

Un deadlock PostgreSQL peut interrompre une livraison après la confirmation
d’un envoi et avant l’envoi à la forge suivante. Le reçu déjà attesté reste
utilisable comme preuve. La reprise actuelle exige toutes les étapes de
forge vierges et laisse le reçu bloqué.

## What Changes

- Reprendre le reçu et le commit existants en comparant chaque forge avec
  l’état attendu d’après son reçu et ses références gelées.
- Réserver les reprises de transaction aux écritures locales de suivi.
  Un envoi confirmé est conservé et un dispatch indéterminé reste protégé.
- Conserver les archives de reprise du commit et du retrait de worktree
  et qualifier plusieurs ordres de forges et un résultat divergent.
