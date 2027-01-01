## Context

Le reçu terminal de type `ted-preflight-probe` enregistre le refus attendu d’un prévol exclusif et son ancrage natif. Le RUN est CLOSED. La progression ordinaire repose sur des passages exécutés et ne valorise pas ce reçu.

## Goals / Non-Goals

- Compléter le cycle du même RUN sur des preuves actuelles et corrélées.
- Préserver les reçus, l’état terminal, l’identité et les mesures historiques.
- Interdire toute admission TED, création d’archive OpenSpec, livraison ou réouverture des capacités de codage de la sonde.

## Decisions

1. Réutiliser la reprise CAB avec aperçu, empreinte, verrou sur le RUN, reçu stable et contrôle du SID propriétaire. Un événement de complétion et le reçu de reprise sont écrits dans la même transaction.
2. Corréler le refus, la tentative, le reçu logique et l’événement terminal original. Revérifier les protections et l’absence de source métier. Déduire les dispositions des clés du profil courant. Le prévol et la clôture reprennent leurs preuves originales. La vérification administrative confirme leur corrélation et l’absence d’effets. Les autres étapes reçoivent une dispense explicite.
3. Projeter ces dispositions depuis leur événement dédié. Conserver les statuts séparés et les métriques des passages réels. La complétion n’est admissible que sur une sonde typée et sans validation de passage contradictoire.

## Risks / Trade-offs

- Une divergence de reçu ou une activité protégée bloque l’application et laisse le RUN dans son état initial.
- Le changement de projection est limité aux RUN munis de leur reçu de complétion.
