## Réalisation

- [x] 1. Conserver le fichier et le point de restauration de la migration pendant une installation attestable.
- [x] 2. Réintégrer une migration attestée dans la reprise du même RUN, sans rejouer le DDL.
- [x] 3. Qualifier PostgreSQL isolé, le delta OpenSpec, le refus sur divergence et la reprise idempotente.

Sous-lot `rebase-active-ted-with-applied-migration-after-cabu`, code non attribué.

## Provenance

`generalize-ted-stateful-plans` fournit les plans additifs et les vérifications PostgreSQL. `requalify-reported-ted-before-publication` fournit la vérification d’une migration déjà acquise après report. `rebase-active-ted-after-attested-cabu` fournit la reprise pré-report et les points de restauration distincts.

## Qualification

Le reçu `STAGE-1268-10-openspec` valide le delta strict. Le reçu
`TEDMIG-pg-fixture-qualification` couvre 18 tests, dont l’application
additive sur PostgreSQL isolé, la conservation de la donnée et de l’unique
inscription Django, le refus sur schéma divergent et la conservation des
octets du fichier hors inventaire. La transition du paquet est simulée
dans l’atelier. L’installation CABU et le retour sur une migration active
suivent des preuves distinctes.
