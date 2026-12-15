## Why

L’administration CAB doit permettre d’associer une clé au fournisseur dès sa saisie et de suivre les modèles et tarifs officiels OpenAI.

## What Changes

- Ajouter une saisie masquée avec un bouton œil dans l’Overview Fournisseur.
- Préconfigurer les URL OpenAI et enrichir les modèles autorisés avec les tarifs officiels.
- Planifier un créneau automatique aléatoire par journée UTC.

## Impact

L’évolution couvre l’administration des agents, la qualification PostgreSQL et navigateur et l’amorçage de la ligne OpenAI.


## Reprise partielle

Le change `edit-stored-agent-api-keys` réutilise le champ masqué et le bouton œil de la tâche 1.1 dans le tableau Clés API pour la consultation individuelle d’une clé enregistrée. La saisie groupée du fournisseur, le catalogue OpenAI et les validations d’origine restent couverts par cette archive.
