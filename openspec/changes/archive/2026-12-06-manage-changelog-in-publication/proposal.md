# Gérer le changelog dans la Publication CAB

## Pourquoi

Le journal de versions est aujourd’hui traité par des prompts de codage et
reste indépendant du commit publié. CAB doit demander, valider et inclure
le journal au moment où il connaît le périmètre et la version de livraison.

## Ce qui change

- Ajouter Changelog comme première Action de l’étape 11 des sessions de
  codage concernées, y compris sans publication autorisée.
- Réserver la racine `CHANGELOG.md` exclusivement pour cette Action.
- Déléguer la rédaction au LLM et contrôler la structure, les dates et
  l’indexation avant d’admettre la publication.
- Retirer les règles de journal des prompts SCM et SCMP et les transférer
  au protocole CAB distribué.
