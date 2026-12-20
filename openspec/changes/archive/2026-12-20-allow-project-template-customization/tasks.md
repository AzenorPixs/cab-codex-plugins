# Tâches

- [x] Persister le mode local par projet et fichier, puis protéger les écritures et le retour au modèle général.
- [x] Activer l’édition des deux fiches et contrôler l’overview et les états du bouton.
- [x] Qualifier la persistance, les conflits, l’isolation et la révision active Web et Python.
- [x] Vérifier le delta OpenSpec et le report TED avant archivage.

## Revue factuelle

- CAB 3164, 3165 et 3166 qualifient 14 tests Python, le delta OpenSpec et TypeScript sur la révision active TED. La bascule du contrôleur PostgreSQL préserve le schéma.
- CAB 3167, 3168 et 3169 répètent les contrôles sur le worktree après report.
- Le portail actif présente 22 fichiers concordants entre disque et API, avec 11 flux Electric filtrés et concordants après rattrapage. Quatre requêtes d’écriture à empreinte périmée ont été refusées par l’API sans effet.
- Le navigateur d’interaction était indisponible. L’alignement et le parcours de clic n’ont pas fait l’objet d’une recette visuelle.

## Provenance

- `add-live-project-template-catalog` fournit la réconciliation, la persistance PostgreSQL, la projection Electric et les contrôles d’isolation (CAB 3067, 3068, 3059 et 3070). Les scénarios des deux documents sont revalidés dans les deux positions.
- `edit-distributed-project-templates` et `add-project-template-catalog` fournissent les contrôles d’édition, de droits et de révision du catalogue général. L’édition locale reprend ces critères.
- `fix-project-template-navigation-and-devops-structure` et `complete-project-template-catalog` fournissent l’ouverture des fiches (CAB 3087 et 3088) et la couverture du catalogue. Le parcours des deux fichiers est revalidé.
