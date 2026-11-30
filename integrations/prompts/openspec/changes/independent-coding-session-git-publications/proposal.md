# GIT08 — Publications Git indépendantes pour les sessions de codage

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

## Pourquoi

Les prompts de codage arrêtent actuellement la chaîne après l'échec d'une publication distante. Une erreur d'authentification Forgejo empêche ainsi les tentatives GitHub et GitLab pourtant configurées.

## Changement

Exécuter les publications du même commit local vers Forgejo, GitHub et GitLab indépendamment, dans l'ordre existant. Consigner séparément les succès, échecs et non-applications ; l'échec d'un fournisseur ne bloque pas les suivants. Préciser l'usage des paires de fichiers username/token via un helper Git local, sans exposer les valeurs. Un commit local ou un tag local non vérifié empêche les publications dépendantes.

## Portée

Mettre à jour les sept prompts de codage, leur index et le cadrage technique commun, puis aligner la spécification `coding-session-git`.
