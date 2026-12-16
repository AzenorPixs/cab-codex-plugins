# Tâches

- [x] 1. Disposer la page en deux colonnes adaptatives et vérifier les interactions dans Chromium et Firefox.
- [x] 2. Initialiser WTFPL, lire le catalogue complet et enregistrer un choix valide. Vérifier la migration, sa réversion, la persistance et les droits en PostgreSQL isolé.
- [x] 3. Mettre à jour la documentation et valider le change OpenSpec.

## Vérifications

La recette CAB du 16 décembre 2026 a terminé avec trois codes de sortie 0.

- `STAGE-1188-12-interface` vérifie la construction TypeScript et Vite, la disposition Chromium et Firefox à 1 280 et 480 px, le menu et l’enregistrement suivi d’un rechargement sur une API de recette.
- `STAGE-1188-12-postgresql` vérifie l’initialisation et la réversion de la migration, les 776 licences, la persistance, le refus des identifiants invalides et des révisions périmées, ainsi que l’accès administrateur sur PostgreSQL isolé.
- `STAGE-1188-12-openspec` valide le change en mode strict. La comparaison du canon et de l’archive est prévue à l’étape 9.

README présente le paramétrage utilisateur, BUILD décrit la migration et son retour, et la carte référence le change. Les règles générales et l’inventaire d’environnement demeurent applicables.
