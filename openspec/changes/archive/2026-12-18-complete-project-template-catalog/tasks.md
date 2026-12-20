# Tâches

- [x] catalogue.1 Réconcilier fichiers, fiches, versions et projection du catalogue. Vérifier l’accès latéral à Licences et les droits des éditeurs.
- [x] devops.1 Reprendre et qualifier les collecteurs DIU par rubrique. Adapter les sources et l’identité à la configuration CAB.
- [x] devops.2 Générer au démarrage et selon l’échéance quotidienne, ajouter Régénérer et vérifier l’intégrité du document, de PostgreSQL et d’Electric.
- [x] projet.1 Copier DEVOPS.md uniquement quand il manque, et aligner la version des cinq documents édités côté projet.
- [x] recette.1 Vérifier l’intégration, l’ouverture des fiches, les régressions et la cohérence OpenSpec et documentaire.

Repères techniques provisoires. Code de lot non attribué.

## Preuves du RUN

- 3006 et 3007 : OpenSpec strict et huit tests Python réussis.
- 3005 et `templates-s7-vite-01` : typage TypeScript et construction Web réussis.
- `templates-s7-browser-01` : Chromium et Firefox sur le tableau, le lien latéral Licences, la fiche DEVOPS et la fiche PROJECT en accès direct. L’API du navigateur est simulée dans l’atelier.
- `templates-s7-postgresql-01` : huit tests sur PostgreSQL 17 isolé, stockage du SHA-256, exclusion de la ligne historique Licence, création sans recouvrement, déclenchements et version de la copie documentaire.
- La diffusion utilise la projection Electric existante. La publication des sources et l’activation du service se vérifient sur leurs reçus respectifs.

## Reprise partielle

[allow-project-template-customization](../2026-12-20-allow-project-template-customization/) reprend ce périmètre. Couverture et ouverture des deux entrées reprises pour le parcours personnalisé. L’inventaire complet et la génération DEVOPS restent documentés ici.
Les tâches et preuves ci-dessus conservent leur état historique.
