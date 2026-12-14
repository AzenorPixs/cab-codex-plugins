## Réalisation

- [x] Appliquer les transferts publiés admissibles à la copie principale en préservant les modifications extérieures.
- [x] Conditionner la Clôture et exposer une reprise attestée lorsque le report est incomplet.
- [x] Vérifier le report ciblé, l’idempotence, le conflit réel et la préservation des statistiques.

## Vérifications

- OpenSpec strict et la recette de projection Git ont réussi dans l’atelier. Reçus `STAGE-1150-9-openspec-projection` et `STAGE-1150-9-reconciliation-du-report`.
- Une fixture Git complète a vérifié la suppression d’un fichier, la concordance sur une tête ultérieure et la conservation d’un conflit réel. Reçu `projection-scoped-git-suppression-et-tete-avancee`.
- Les essais préservent un fichier indexé par un autre RUN, des modifications locales étrangères et un rapport modifié. Le lot comparé reste limité à la publication.
