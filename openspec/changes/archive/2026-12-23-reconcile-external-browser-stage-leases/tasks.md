## Réalisation

- [x] 1. Corréler les baux de navigateurs au banc Docker et aux opérations de recette.
- [x] 2. Attester le nettoyage et sa vérification, conserver le reçu et les protections d’incertitude.
- [x] 3. Qualifier Chromium et Firefox dans un conteneur dédié, les contrôles de preuve et le delta OpenSpec.

Sous-lot `reconcile-external-browser-stage-leases`, code non attribué.

## Provenance

`add-container-test-resource-locking` et `scope-resource-reservations-to-stage-attempts` fournissent les invariants de réservation et de restitution. `reconcile-local-browser-stage-leases` conserve le parcours des navigateurs locaux. Le nouveau parcours Docker prouve la restitution à partir de la tentative isolée.

## Qualification

OpenSpec strict et neuf tests réussis dans les reçus CAB
`STAGE-1267-9-openspec` et `STAGE-1267-9-browser-release`. Le reçu
`STAGE-1267-9-external-browser` couvre Chromium et Firefox dans un
conteneur Debian 13 sur le banc hvp1-qualification-unix, ainsi que le
nettoyage attesté par le broker. La restitution des baux navigateur
par le moteur correctif est à vérifier après activation CABU.
