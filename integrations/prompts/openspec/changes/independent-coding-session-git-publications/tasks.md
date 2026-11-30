# Tâches

## Politique applicable au 4 novembre 2026

Le cycle Git automatique décrit initialement ci-dessous est remplacé par
la spécification canonique `coding-session-git` : la session SCM/SCMP inclut
le commit et la livraison CI/CD via `diu projects cicd <ID_PROJECT> <VERSION>`
en root, après validation de l’inventaire et sous réserve de sa réconciliation.
Le commit inclut toutes les modifications suivies et tous les nouveaux fichiers
non exclus par `.gitignore`, même non indexés, préexistants ou sans rapport
avec le change, sans sélection selon leur version ni exclusion supplémentaire,
y compris temporaire. `<VERSION>` est un incrément de la
version actuelle. Les autres prompts conservent le commit sur demande
explicite distincte. Les descriptions et coches antérieures
restent des traces des travaux précédents, sans autoriser leur rejeu.
L’inventaire préalable et la réconciliation avant livraison, ainsi que la
mise à jour du `project.env` nécessaire au workflow CI/CD autorisé, suivent
le contrat canonique actuel. Les preuves historiques restent inchangées.
Aucun archivage ni déploiement de GIT08 n’est réalisé ici.

## Contenu initial conservé

- [x] Mettre à jour `coding-session-git` pour autoriser la poursuite après l'échec d'un fournisseur et couvrir l'échec d'authentification Forgejo.
- [x] Mettre à jour les sept prompts de codage direct et piloté pour tenter toutes les destinations configurées indépendamment.
- [x] Mettre à jour `INDEX.md` et `TECHNICAL.md` pour décrire la même règle commune.
- [x] Décrire les paires username/token et leur usage par un helper Git local dans les sept prompts.
- [x] Vérifier les références, la cohérence des résultats et les règles de reprise ciblée.
- [x] Valider le change OpenSpec et les fichiers texte modifiés.
