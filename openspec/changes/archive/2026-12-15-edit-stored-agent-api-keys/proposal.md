## Contexte

Le tableau Clés API permet l’ajout, la vérification et la suppression. Les administrateurs doivent pouvoir consulter sur demande et remplacer le secret d’une clé existante.

## Périmètre

Ajouter un bouton crayon par ligne et une fenêtre d’édition avec un champ masqué et un bouton œil. Conserver l’identité de la clé et son fournisseur. Utiliser le stockage TPM, les droits administrateur et la vérification existants. La lecture individuelle demandée par l’œil utilise une réponse privée sans cache. La liste et la projection Electric restent limitées aux données d’affichage.

## Provenance

- `manage-agent-provider-catalogs` fournit le stockage chiffré et les routes administratives. Réutiliser la tâche de données et revalider la protection des lectures.
- `add-openai-provider-catalog` fournit le champ masqué et l’œil. Revalider ces interactions pour une clé déjà enregistrée.
- `refresh-provider-api-key-health` fournit la vérification, son suivi et la projection publique (tâches 1.1, 1.2 et 2.2). Revalider leur coordination avec le remplacement.
- Les règles de recherche, de tri et de pagination des tableaux constituent des critères de non-régression.

Les archives sources conservent leurs tâches, leurs validations et leurs statistiques.
