## Réalisation

- [x] 1. Exposer la reprise sur preuves natives du bail navigateur local.
- [x] 2. Vérifier le nettoyage, la portée, la concurrence et le rejeu du reçu dans des cas isolés.
- [x] 3. Qualifier les deltas OpenSpec et les tests.

Sous-lot `reconcile-local-browser-stage-leases`, code non attribué.

## Provenance

- `add-container-test-resource-locking` fournit les règles de réservation navigateur et de protection des sessions préexistantes.
- `enforce-tmp-test-workshops-and-cleanup` fournit l’identité de l’atelier et la protection du nettoyage.
- `scope-resource-reservations-to-stage-attempts` et `allow-run-operations-with-owned-resource-leases` fournissent les frontières de passage et de réservation. Les tests de ce change requalifient la reprise locale et les refus. Les preuves historiques et les opérations externes demeurent dans les archives source.

## Qualification

Le reçu CAB `STAGE-1263-8-openspec` valide le delta strict. Le reçu
`STAGE-1263-9-browser-lease-recovery` couvre la compilation Python et cinq
contrôles d’atelier, dont l’appariement des deux baux, l’effet inconnu, la
preuve étrangère, le profil résiduel, l’identité et le refus d’un aperçu
devenu périmé. L’activation du correctif et le retour du déclarant suivent
leurs reçus CCAB.
