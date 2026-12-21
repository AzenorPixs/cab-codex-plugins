## Admissibilité

Le reçu doit porter une livraison versionnée de portée change, une interruption PostgreSQL 40P01 et les preuves locales postcommit complètes. Aucune réservation aval, même libérée, ne doit exister. CAB applique ensuite les contrôles communs de cohérence du reçu, de la version projet, de l’index et des forges. Le même identifiant stable conserve la même preuve et le worker reprend au premier effet aval.

## Provenance

Le change reprend le contrat de recover-delivery-after-postcommit-deadlock pour le profil CICD. recover-postcommit-worktree-projection couvre une frontière ultérieure du cycle et reste distinct. Les archives et leurs preuves historiques sont conservées.
