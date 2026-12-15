## Réalisation

- [x] 1.1 Rapprocher les chemins d’archive et vérifier l’intégrité de l’index selon la sémantique Git.
- [x] 1.2 Reprendre automatiquement la restitution et l’archivage autorisé sur le même RUN.
- [x] 1.3 Qualifier les cas locaux, les divergences, les effets protégés et le redémarrage.

## Preuves de revue

- Comportement natif de `core.filemode` reproduit dans le reçu `finish-cab-check-git-filemode`.
- Quatre tests réussis dans `STAGE-1165-7-cloture-index` sur les modes, l’archive, l’idempotence et les protections de reprise.
- La validation `STAGE-1165-7-openspec-validation` a confirmé le change en strict et les avertissements préexistants du canon.
- La publication, l’activation et la reprise du RUN déclarant seront attestées par leurs reçus.
