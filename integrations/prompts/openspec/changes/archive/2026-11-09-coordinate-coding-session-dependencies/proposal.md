# Choix de pause ou arrêt sur dépendance bloquante

Code non attribué ; attribution éventuelle par ACL après validation.

## Pourquoi

Les prompts de session de codage clôturent automatiquement lorsque les unités
indépendantes sont épuisées et qu'une dépendance reste manquante.

## Changements

- Demander au développeur de choisir entre pause et arrêt habituel avec
  désarmement du RUN lorsqu'il existe.
- Maintenir ouvert le change incomplet et préserver les preuves dans les deux cas.
- Adapter les six prompts de codage directs et pilotés et leurs documents associés.

## Limites

La coordination et les notifications entre sessions relèvent du change CAB
`coordinate-project-coding-sessions`, ouvert et non qualifié au 9 novembre 2026.
Leur intégration ultérieure dans les prompts reste à traiter après qualification
de CAB ; ce change ne prétend pas les implémenter.
