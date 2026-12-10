# Unifier la reprise et le retrait des archives

## Why

Une factorisation demande actuellement une livraison intermédiaire et un RUN
de retrait distinct. Le contrat de couverture du retrait examine seulement
les tâches terminées de l’origine.

## What Changes

- Porter l’accueil et son retrait sélectif dans un seul RUN.
- Nommer le change et le RUN d’après le résultat attendu des tâches.
- Protéger les archives partiellement reprises et consigner les correspondances
  et les éléments restants dans le suivi des tâches.
