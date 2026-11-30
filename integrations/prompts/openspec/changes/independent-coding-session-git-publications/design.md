# Conception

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

La chaîne garde un commit local et un SHA commun. Chaque fournisseur exécute son extraction de paramètres, contrôles d'accès, push de branche, push de tag et vérification dans sa propre étape. Un échec est capturé comme résultat de ce fournisseur, puis l'étape suivante est tentée sans attendre une reprise.

Le commit et le tag locaux restent des prérequis partagés : sans objets locaux vérifiés, les prompts ne peuvent pas annoncer la publication du même SHA. Les règles existantes de lease, d'absence de forçage des tags, d'authentification locale et de vérification distante restent inchangées.

Le bilan présente le commit local et le résultat branche/tag pour chaque fournisseur configuré. Une reprise ultérieure vise uniquement la sous-étape distante en échec si l'état local est inchangé ; elle ne répète ni commit ni publication déjà vérifiée.


Pour HTTPS, les fichiers facultatifs `config/<fournisseur>.username` et `.token` donnent respectivement le nom utilisateur et le mot de passe du protocole credential Git. Un helper éphémère limité à l'hôte les remet à Git sans les exposer au modèle, aux arguments, aux journaux ou à la configuration persistante. Une paire absente/invalide n'affecte que son fournisseur ; les projets sans GitLab n'ont pas besoin de sa paire.
