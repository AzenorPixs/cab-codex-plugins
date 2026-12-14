## Correction et vérification

- [x] Utiliser le répertoire d’écriture du RUN pour contrôler l’index de publication.
- [x] Vérifier un dépôt direct, un worktree divergent du dépôt principal et le refus d’un fichier local divergent.
- [x] Vérifier que l’accès exige le bail de l’Action Changelog de l’étape 11.

- [x] Appliquer l’Action Changelog à tous les nouveaux parcours CAB qui modifient les sources.
- [x] Qualifier l’historique de référence et le report local sur commit et empreintes concordantes.
- [x] Vérifier les profils, les conflits réels, la restitution locale et la stabilité de l’horodatage.

### Preuves de la recette

Le reçu `STAGE-1085-9-changelog-stable` valide le delta et la recette Git
d’un projet indépendant. Le worker réel vérifie la création, la copie
locale, le refus sur tête ou index divergent et la préservation d’un
autre fichier du projet. Les reçus synthétiques reproduisent le cas d’une
préimage connue. Le contrôle teste aussi le bloc local sans publication
et son horodatage stable à la reprise de l’Action.

Avant l’inventaire CICDF, les onze chemins affectés par la projection
incomplète de la livraison 418 ont été récupérés sur empreintes des blobs
publiés. Le Changelog suit sa réservation et sa validation à l’étape 11.

## Reprise partielle

Le change `reconcile-published-worktree-before-closure` reprend la vérification du report du Changelog du RUN après publication. Voir les tâches et preuves de sa [proposition](../2026-12-14-reconcile-published-worktree-before-closure/proposal.md) après archivage. Le présent change conserve l’édition et les contrôles du journal sous son bail, ses tâches, ses preuves et ses statistiques.
